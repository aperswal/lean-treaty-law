#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
export RCLONE_CONFIG_R2_TYPE=s3 RCLONE_CONFIG_R2_PROVIDER=Cloudflare RCLONE_CONFIG_R2_REGION=auto
export RCLONE_CONFIG_R2_NO_CHECK_BUCKET=true RCLONE_CONFIG=/dev/null
export RCLONE_CONFIG_R2_ACCESS_KEY_ID="$R2_ACCESS_KEY_ID"
export RCLONE_CONFIG_R2_SECRET_ACCESS_KEY="$R2_SECRET_ACCESS_KEY"
export RCLONE_CONFIG_R2_ENDPOINT="https://$CLOUDFLARE_ACCOUNT_ID.r2.cloudflarestorage.com"
treaties=r2:lean-law/treaties
name="treaty-$JOB-$SHARD"

report() {
  printf '%s %s\n' "$1" "$(date -u +%FT%TZ)" | rclone rcat "r2:lean-law/status/$name.txt"
}

finish() {
  code=$?
  rclone copyto /tmp/job.log "r2:lean-law/status/$name.log" || true
  if [ "$code" -eq 0 ]; then report ok; else report "fail $code"; fi
}

check() {
  rclone copy "$treaties/unts" src-data/unts --include "v*.txt" --transfers 64
  uv run --no-sync untreaty generate --src src-data/unts --out . --workers "$(nproc)"
  rclone copy results "$treaties/results/generate"
  status=0
  JOBS=3 sh tools/build-all.sh > results/build-log.txt 2>&1 || status=$?
  rclone copy results "$treaties/results"
  rclone copy Gen "$treaties/Gen" --transfers 32
  rclone copy LawKit "$treaties/LawKit" --transfers 32
  return "$status"
}

compare() {
  rclone copy "$treaties/unts" src-data/unts --include "v*.txt" --transfers 64
  uv run --no-sync untreaty compare --src src-data/unts --out . --workers "$(nproc)"
  rclone copy results/language-mismatches.csv "$treaties/results"
}

ended() {
  rclone copy "$treaties/unts" src-data/unts --include "v*.txt" --transfers 64
  uv run --no-sync untreaty ended --src src-data/unts --out . --workers "$(nproc)"
  rclone copy results/ended-references.csv "$treaties/results"
}

figures() {
  rclone copyto "$treaties/figures-request.json" tools/figures.json 2>/dev/null || true
  mkdir -p /tmp/pdf
  for volume in $(python3 -c 'import json; print(" ".join(sorted({str(f["volume"]) for f in json.load(open("tools/figures.json"))})))'); do
    curl -sSfL -A "lean-treaty-law" -o "/tmp/pdf/v$volume.pdf" "https://treaties.un.org/doc/Publication/UNTS/Volume%20$volume/v$volume.pdf"
    sleep 2
  done
  uv run --no-sync python tools/figures.py tools/figures.json /tmp/pdf /tmp/figures
  rclone copy /tmp/figures "$treaties/figures"
}

trap finish EXIT
exec > /tmp/job.log 2>&1
report running
case "$JOB" in
  check) check ;;
  compare) compare ;;
  ended) ended ;;
  figures) figures ;;
  *) echo "unknown job $JOB"; exit 64 ;;
esac
