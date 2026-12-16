#!/bin/sh
# On the home router (2026-12-03 ~15:50 Beijing, user: "停涨就取消收回"; since ~16:45 also "自动再交，那种卡了好久的僵尸任务
# 停一下"): watch the second trial account's batch jobs; cancel each one that answered a wave once its count stops
# rising, and each one that answered nothing for 40 minutes; collect every job that ends; resubmit each model's free
# calls as one new job (bench_harvest.py). The watcher (bench/router_batch2.sh) is paused meanwhile so that two
# collects never run at once; it resumes when the harvest exits cleanly. A crash restarts the harvest after a minute.
# Log: logs/harvest2.log. Stop: kill $(cat logs/harvest2.pid); docker stop isoflaw-harvest2
R=/srv/isoflaw
cd $R || exit 1
echo $$ > logs/harvest2.pid
kill $(cat logs/batch2.pid) 2>/dev/null
while docker ps --format '{{.Names}}' | grep -q '^isoflaw-batch2$'; do sleep 5; done  # let a running pass finish
while :; do
  docker run --rm --name isoflaw-harvest2 -v $R:/w -w /w -e ISOFLAW_ENV=/w/secrets/env-trial2 \
    -e ISOFLAW_ADC=/w/secrets/adc-trial2.json -e BATCH_JOBS=bench/batch-jobs-trial2.json \
    -e VERTEX_DEFERRED_JOBS=bench/deferred-jobs-trial2.json \
    isoflaw:latest python -u bench_harvest.py "$@"
  rc=$?
  echo "$(date +%F' '%T) harvest exited with $rc"
  [ $rc -eq 0 ] && break
  sleep 60
done
rm -f logs/harvest2.pid
echo "$(date +%F' '%T) resuming the batch watcher"
nohup sh bench/router_batch2.sh >> logs/batch2.log 2>&1 < /dev/null &
