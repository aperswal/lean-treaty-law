#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
set -a
. ./.env
set +a
action="$1"
job="$2"
of="${3:-1}"
endpoint="${CLOUD_URL:?set CLOUD_URL in .env}/jobs/$job?of=$of"

call() {
  curl -sS --fail-with-body -X "$1" -H "Authorization: Bearer $JOB_TOKEN" "$endpoint"
}

running() {
  call GET | python3 -c 'import json, sys; print(json.load(sys.stdin)["running"])'
}

case "$action" in
  start) call POST ;;
  stop) call DELETE ;;
  status) call GET ;;
  wait)
    while [ "$(running)" -gt 0 ]; do sleep 60; done
    call GET
    ;;
  *) echo "usage: tools/cloud.sh start|stop|status|wait <job> [shards]" >&2; exit 64 ;;
esac
