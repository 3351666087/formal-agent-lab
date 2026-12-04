#!/bin/sh
# One-off, 2026-12-02: Granite 4.2 8B is rerun with thinking off (bench_local.py, EXTRA). Stop the scoring loop, wait
# for any scoring container, set the router's copy of its thinking-mode answers aside, drop their cached scores,
# then restart the loop (which pulls the new answers from the cluster).
R=/srv/isoflaw
cd $R || exit 1
[ -f logs/score.pid ] && kill "$(cat logs/score.pid)" 2>/dev/null
while docker ps --no-trunc --format '{{.Command}}' | grep -qE 'bench_score|bench_analyze|bench_batch'; do sleep 10; done
mkdir -p bench/aside
[ -f bench/results-granite-4.2-8b.jsonl ] && mv bench/results-granite-4.2-8b.jsonl bench/aside/granite-4.2-8b-thinking.jsonl
docker run --rm -v $R:/w -w /w isoflaw:latest python bench/purge_scores.py granite-4.2-8b
nohup setsid sh bench/router_score.sh >> logs/score.log 2>&1 < /dev/null &
echo "scoring loop restarted"
