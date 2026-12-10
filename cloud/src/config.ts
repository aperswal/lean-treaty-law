import { z } from "zod";

export type Secrets = z.infer<typeof secretsSchema>;

const secretsSchema = z.object({
  JOB_TOKEN: z.string().min(32),
  R2_ACCESS_KEY_ID: z.string().min(1),
  R2_SECRET_ACCESS_KEY: z.string().min(1),
  CLOUDFLARE_ACCOUNT_ID: z.string().regex(/^[0-9a-f]{32}$/),
});

export function readSecrets(env: unknown): Secrets {
  return secretsSchema.parse(env);
}
