#!/bin/sh
# On the home router (2026-12-03 afternoon, user: "把这几千条在Batch Inference赌一下，为了避免触发风控，直接global交两个大任务就好了，
# 两个项目都交一下"): the second trial account's large batch jobs (one global job per model per project, submitted once with
# `bench_batch.py --submit --split`). Every 10 minutes this only reads: it prints each open job's count to the log and to
# bench/batch-progress-batch-jobs-trial2.json (live page), and collects jobs that have ended. It never cancels or resubmits.
# Log: logs/batch2.log. Stop with: kill $(cat /srv/isoflaw/logs/batch2.pid)
R=/srv/isoflaw
cd $R || exit 1
echo $$ > logs/batch2.pid
while :; do
  docker run --rm --name isoflaw-batch2 -v $R:/w -w /w -e ISOFLAW_ENV=/w/secrets/env-trial2 \
    -e ISOFLAW_ADC=/w/secrets/adc-trial2.json -e BATCH_JOBS=bench/batch-jobs-trial2.json \
    -e VERTEX_DEFERRED_JOBS=bench/deferred-jobs-trial2.json \
    isoflaw:latest python -u bench_batch.py --progress --collect || echo "$(date +%F' '%T) pass failed"
  sleep 600
done
