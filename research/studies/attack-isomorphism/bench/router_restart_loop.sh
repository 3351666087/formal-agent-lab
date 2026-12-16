#!/bin/sh
# On the home router: restart the 30-minute scoring loop (after its script changed), keeping all scores. Waits for a
# scoring step that is still running, so two loops never score at once.
R=/srv/isoflaw
cd $R
[ -f logs/score.pid ] && kill "$(cat logs/score.pid)" 2>/dev/null
while docker ps --no-trunc --format '{{.Command}}' | grep -qE 'bench_score|bench_analyze|bench_batch'; do sleep 10; done
nohup setsid sh bench/router_score.sh >> logs/score.log 2>&1 < /dev/null &
echo "scoring loop restarted"
