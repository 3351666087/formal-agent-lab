#!/bin/sh
# On the home router: start the fresh draw of the BN baseline (bench/analysis-plan.md, Amendment 2026-12-15 K):
# W on BN dangling for the 67 items of Amendment J, three answers, the five open Qwen models and the two Gemma
# models. Result files of their own, in bench/essence/supp4/. The calls go out as answer 0 of every cell, then
# answer 1, then answer 2, twice over (the second time only what failed), so that the spending cap leaves whole
# answer rounds. The guard (bench/essence/supp4_guard.sh) stops the paid container at the cap in
# bench/essence/supp4-cap.txt. The Gemma container uses the one Gemini API key that works (secrets/env-gemma).
#   ssh docker-final 'sh -s' < bench/router_supplement4.sh
R=/srv/isoflaw
cd $R || exit 1
mkdir -p bench/essence/supp4
[ -f bench/essence/supp4-cap.txt ] || { echo "no bench/essence/supp4-cap.txt"; exit 1; }
run() {  # run <container name> <env file> <command>
  name=$1; env=$2; shift 2
  docker rm -f "$name" > /dev/null 2>&1
  docker run -d --name "$name" --restart on-failure -v $R:/w -w /w -e ISOFLAW_ENV=/w/secrets/$env \
    -e ISOFLAW_BLOCK=essence -e ISOFLAW_PART=b isoflaw:latest "$@"
}
rounds() {  # rounds <results file> <subjects...>
  out=$1; shift
  echo "for p in 1 2; do for r in 0 1 2; do python -u bench_run.py --subjects $* --rep \$r --out $out; done; done"
}
D=bench/essence/supp4
run isoflaw-supp4-b-qwen env sh -c "$(rounds $D/results-b-qwen-open.jsonl qwen3.5-27b qwen3.8-27b qwen3.6-35b-a3b qwen3.5-35b-a3b qwen3.6-27b)"
run isoflaw-supp4-b-gemma env-gemma sh -c "$(rounds $D/results-b-gemma.jsonl gemma-4-31b-it gemma-4-26b-a4b-it)"
nohup sh bench/essence/supp4_guard.sh >> bench/essence/supp4-guard.log 2>&1 < /dev/null &
echo $! > logs/supp4-guard.pid
sleep 25
date
docker ps --format '{{.Names}}\t{{.Status}}' | grep isoflaw-supp4
for c in isoflaw-supp4-b-qwen isoflaw-supp4-b-gemma; do echo "== $c"; docker logs --tail 3 $c 2>&1 | cut -c1-300; done
tail -2 bench/essence/supp4-guard.log
