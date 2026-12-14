#!/bin/sh
# On the home router: start the API models' runs of the second supplement (bench/analysis-plan.md, Amendment
# 2026-12-14 I): wording BX (ISOFLAW_PART=x+, with the positive control) and the thinking switch (ISOFLAW_PART=t).
# Result files of their own, in bench/essence/supp2/. Paid models send every cell's answer 0, then answer 1, then
# answer 2, twice over (the second time only what failed), so that the spending cap leaves whole answer rounds.
# The guard (bench/essence/supp2_guard.sh) stops the paid containers at the cap in bench/essence/supp2-cap.txt.
#   ssh docker-final 'sh -s' < bench/router_supplement2.sh
R=/srv/isoflaw
cd $R || exit 1
mkdir -p bench/essence/supp2
[ -f bench/essence/supp2-cap.txt ] || { echo "no bench/essence/supp2-cap.txt"; exit 1; }
run() {  # run <container name> <ISOFLAW_PART> <command>
  name=$1; part=$2; shift 2
  docker rm -f "$name" > /dev/null 2>&1
  docker run -d --name "$name" --restart on-failure -v $R:/w -w /w -e ISOFLAW_ENV=/w/secrets/env \
    -e ISOFLAW_BLOCK=essence -e ISOFLAW_PART="$part" isoflaw:latest "$@"
}
rounds() {  # rounds <results file> <subjects...>: the shell command that sends the three answer rounds, twice
  out=$1; shift
  echo "for p in 1 2; do for r in 0 1 2; do python -u bench_run.py --subjects $* --rep \$r --out $out; done; done"
}
D=bench/essence/supp2
run isoflaw-supp2-x-qwen x+ sh -c "$(rounds $D/results-x-qwen-open.jsonl qwen3.5-27b qwen3.8-27b qwen3.6-35b-a3b qwen3.5-35b-a3b qwen3.6-27b)"
run isoflaw-supp2-x-q4max x+ sh -c "$(rounds $D/results-x-qwen4-max.jsonl qwen4-max)"
run isoflaw-supp2-think-q4max t sh -c "$(rounds $D/results-think-qwen4-max.jsonl qwen4-max@nothink)"
run isoflaw-supp2-think-qwen t sh -c "$(rounds $D/results-think-qwen-open.jsonl qwen3.5-27b@think qwen3.8-27b@think qwen3.6-35b-a3b@think qwen3.5-35b-a3b@think qwen3.6-27b@think)"
# not billed: one container, the two parts one after the other, so that a model never has both at once on its key
run isoflaw-supp2-gemma x+ sh -c "for p in 1 2; do ISOFLAW_PART=x+ python -u bench_run.py --subjects gemma-4-31b-it gemma-4-26b-a4b-it --out $D/results-x-gemma.jsonl; ISOFLAW_PART=t python -u bench_run.py --subjects gemma-4-31b-it@think-min gemma-4-26b-a4b-it@think-min --out $D/results-think-gemma.jsonl; done"
nohup sh bench/essence/supp2_guard.sh >> bench/essence/supp2-guard.log 2>&1 < /dev/null &
echo $! > logs/supp2-guard.pid
sleep 25
date
docker ps --format '{{.Names}}\t{{.Status}}' | grep isoflaw-supp2
for c in isoflaw-supp2-x-qwen isoflaw-supp2-x-q4max isoflaw-supp2-think-q4max isoflaw-supp2-think-qwen isoflaw-supp2-gemma; do echo "== $c"; docker logs --tail 3 $c 2>&1 | cut -c1-300; done
tail -2 bench/essence/supp2-guard.log
