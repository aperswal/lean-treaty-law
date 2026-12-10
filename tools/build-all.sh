#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
lake build LawKit
ls Gen/*.lean 2>/dev/null | xargs -P "${JOBS:-4}" -I{} sh -c 'if lake env lean "$1" >/dev/null 2>"$1.err"; then echo "PASS $1"; rm -f "$1.err"; else echo "FAIL $1"; cat "$1.err"; fi' _ {} | sort > results/shard-status.txt
cat results/shard-status.txt
! grep -q '^FAIL' results/shard-status.txt
