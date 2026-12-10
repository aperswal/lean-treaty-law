import { DurableObject } from "cloudflare:workers";
import { z } from "zod";
import { readSecrets, type Secrets } from "./config";

export interface JobRun {
  job: Job;
  shard: number;
  of: number;
}

export interface ShardState {
  shard: number;
  running: boolean;
  status: string;
}

const JOBS = ["check", "compare", "ended", "figures"] as const;
type Job = (typeof JOBS)[number];
const MAX_SHARDS = 64;
const STATUS_PREFIX = "status/treaty-";
const GENERATION = "g16";
const SIX_HOURS_MS = 6 * 60 * 60 * 1000;
const HTTP_ACCEPTED = 202;
const HTTP_BAD_REQUEST = 400;
const HTTP_UNAUTHORIZED = 401;
const JOB_PATH = /^\/jobs\/([a-z]+)$/;

const runSchema = z.object({
  job: z.enum(JOBS),
  of: z.coerce.number().int().min(1).max(MAX_SHARDS),
});

export class Runner extends DurableObject<Env> {
  constructor(ctx: DurableObjectState, env: Env) {
    super(ctx, env);
    const container = ctx.container;
    if (container?.running) {
      void ctx.blockConcurrencyWhile(() => container.setInactivityTimeout(SIX_HOURS_MS));
    }
  }

  async start(run: JobRun): Promise<boolean> {
    const container = this.ctx.container;
    if (!container) throw new Error("Runner has no container configured");
    if (container.running) return false;
    const image = container.images["base"];
    if (!image) throw new Error("Runner image 'base' is missing from wrangler.jsonc");
    container.start({
      image,
      instance: "standard-4",
      enableInternet: true,
      env: jobEnv(readSecrets(this.env), run),
    });
    await container.setInactivityTimeout(SIX_HOURS_MS);
    this.ctx.waitUntil(container.monitor().catch((error: unknown) => console.error(error)));
    return true;
  }

  running(): boolean {
    return this.ctx.container?.running ?? false;
  }

  async stop(): Promise<boolean> {
    const container = this.ctx.container;
    if (!container?.running) return false;
    await container.destroy();
    return true;
  }
}

function jobEnv(secrets: Secrets, run: JobRun): Record<string, string> {
  return {
    JOB: run.job,
    SHARD: String(run.shard),
    OF: String(run.of),
    R2_ACCESS_KEY_ID: secrets.R2_ACCESS_KEY_ID,
    R2_SECRET_ACCESS_KEY: secrets.R2_SECRET_ACCESS_KEY,
    CLOUDFLARE_ACCOUNT_ID: secrets.CLOUDFLARE_ACCOUNT_ID,
  };
}

function authorized(request: Request, secrets: Secrets): boolean {
  const given = new TextEncoder().encode(request.headers.get("Authorization") ?? "");
  const expected = new TextEncoder().encode(`Bearer ${secrets.JOB_TOKEN}`);
  return given.byteLength === expected.byteLength && crypto.subtle.timingSafeEqual(given, expected);
}

function shardRuns(job: Job, of: number): JobRun[] {
  return Array.from({ length: of }, (_, shard) => ({ job, shard, of }));
}

async function startJob(env: Env, job: Job, of: number): Promise<Response> {
  const runs = shardRuns(job, of);
  const started = await Promise.all(
    runs.map((run) => env.RUNNER.getByName(`${GENERATION}:${run.job}-${run.shard}`).start(run)),
  );
  return Response.json({ job, of, started: started.filter(Boolean).length }, { status: HTTP_ACCEPTED });
}

async function stopJob(env: Env, job: Job, of: number): Promise<Response> {
  const stopped = await Promise.all(
    shardRuns(job, of).map((run) => env.RUNNER.getByName(`${GENERATION}:${run.job}-${run.shard}`).stop()),
  );
  return Response.json({ job, of, stopped: stopped.filter(Boolean).length });
}

async function shardState(env: Env, run: JobRun): Promise<ShardState> {
  const name = `${run.job}-${run.shard}`;
  const [running, status] = await Promise.all([
    env.RUNNER.getByName(`${GENERATION}:${name}`).running(),
    env.BUCKET.get(`${STATUS_PREFIX}${name}.txt`).then((object) => object?.text() ?? "none"),
  ]);
  return { shard: run.shard, running, status: status.trim() };
}

async function jobState(env: Env, job: Job, of: number): Promise<Response> {
  const shards = await Promise.all(shardRuns(job, of).map((run) => shardState(env, run)));
  return Response.json({ job, of, running: shards.filter((s) => s.running).length, shards });
}

export default {
  async fetch(request: Request, env: Env): Promise<Response> {
    const secrets = readSecrets(env);
    if (!authorized(request, secrets)) {
      return Response.json({ error: "missing or wrong bearer token" }, { status: HTTP_UNAUTHORIZED });
    }
    const url = new URL(request.url);
    const parsed = runSchema.safeParse({
      job: JOB_PATH.exec(url.pathname)?.[1],
      of: url.searchParams.get("of") ?? "1",
    });
    if (!parsed.success) {
      return Response.json({ error: z.prettifyError(parsed.error) }, { status: HTTP_BAD_REQUEST });
    }
    const { job, of } = parsed.data;
    if (request.method === "POST") return startJob(env, job, of);
    if (request.method === "DELETE") return stopJob(env, job, of);
    return jobState(env, job, of);
  },
} satisfies ExportedHandler<Env>;
