# Lean Treaty Law

The UN Treaty Series in Lean 4. Lean's kernel proves which references from one article to another point at nothing.

16,206 treaties from 3,224 volumes. 8 confirmed errors. Read [article.md](article.md) or watch [the video](media/lean-treaty-law.mp4).

## Setup

Needs [uv](https://docs.astral.sh/uv/) and [elan](https://github.com/leanprover/elan).

```sh
uv sync
make verify      # lint, types, complexity, dead code, tests
```

## Run

Put one `pdftotext -layout` file per volume in `src-data/unts/v<n>.txt`. The PDFs are at `https://treaties.un.org/doc/Publication/UNTS/Volume%20<n>/v<n>.pdf`.

```sh
make generate    # writes Gen/*.lean and results/
make lean        # kernel-checks every shard
```

To run it on Cloudflare instead, set `CLOUD_URL` and `JOB_TOKEN` in `.env`, then:

```sh
cd cloud && pnpm install && pnpm exec wrangler deploy && cd ..
sh tools/cloud.sh start check
```

## Output

`results/faults.csv` lists every reference Lean proved points at nothing. `results/counts.json` has the totals.

## License

Apache 2.0. See `LICENSE`.
