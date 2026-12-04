#!/bin/sh
# On the home router: (re)start the API-subject runner as a detached Docker container. Safe to rerun: the
# runner skips calls that already succeeded, so restarting after new items arrive only runs what is missing.
#   sh bench/router_run.sh                 # all API subjects
#   sh bench/router_run.sh --limit 2       # smoke test, 2 calls per subject
set -u
R=/srv/isoflaw
docker rm -f isoflaw-api >/dev/null 2>&1
docker run -d --name isoflaw-api --restart on-failure:20 \
  -v $R:/w -w /w -e ISOFLAW_ENV=/w/secrets/env -e ISOFLAW_ADC=/w/secrets/adc-trial.json -e PYTHONUNBUFFERED=1 \
  isoflaw:latest python bench_run.py --subjects gemma-4-31b-it gemma-4-26b-a4b-it \
  qwen3.8-27b qwen3.6-27b qwen3.5-27b qwen3.6-35b-a3b qwen3.5-35b-a3b deepseek-r1-distill-qwen-1.5b "$@" >/dev/null
echo "started isoflaw-api; logs: docker logs -f isoflaw-api"
