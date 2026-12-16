#!/bin/sh
# On the home router: rescore code execution from scratch, then start the 30-minute scoring loop in the background.
R=/srv/isoflaw
cd $R
[ -f logs/score.pid ] && kill "$(cat logs/score.pid)" 2>/dev/null
rm -f bench/scores/exec.jsonl
docker run --rm --network none --memory 2g -v $R:/w -w /w isoflaw:latest python bench_score.py --exec
nohup setsid sh bench/router_score.sh > logs/score.log 2>&1 < /dev/null &
echo "scoring loop started"
