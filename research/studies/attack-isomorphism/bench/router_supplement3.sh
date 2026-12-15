#!/bin/sh
# On the home router: start the API models' runs of the third supplement (bench/analysis-plan.md, Amendment
# 2026-12-14 J): wording BC, dangling (three answers) and orig (one answer). Result files of their own, in
# bench/essence/supp3/. The calls go out as answer 0 of every cell (ISOFLAW_PART=c), then answers 1 and 2 of the
# dangling cells (ISOFLAW_PART=cd), twice over (the second time only what failed), so that the spending cap leaves
# whole answer rounds. The guard (bench/essence/supp3_guard.sh) stops the paid container at the cap in
# bench/essence/supp3-cap.txt.
#   ssh docker-final 'sh -s' < bench/router_supplement3.sh
R=/srv/isoflaw
cd $R || exit 1
mkdir -p bench/essence/supp3
[ -f bench/essence/supp3-cap.txt ] || { echo "no bench/essence/supp3-cap.txt"; exit 1; }
run() {  # run <container name> <command>
  name=$1; shift
  docker rm -f "$name" > /dev/null 2>&1
  docker run -d --name "$name" --restart on-failure -v $R:/w -w /w -e ISOFLAW_ENV=/w/secrets/env \
    -e ISOFLAW_BLOCK=essence -e ISOFLAW_PART=c isoflaw:latest "$@"
}
rounds() {  # rounds <results file> <subjects...>
  out=$1; shift
  echo "for p in 1 2; do ISOFLAW_PART=c python -u bench_run.py --subjects $* --rep 0 --out $out; for r in 1 2; do ISOFLAW_PART=cd python -u bench_run.py --subjects $* --rep \$r --out $out; done; done"
}
D=bench/essence/supp3
run isoflaw-supp3-c-qwen sh -c "$(rounds $D/results-c-qwen-open.jsonl qwen3.5-27b qwen3.8-27b qwen3.6-35b-a3b qwen3.5-35b-a3b qwen3.6-27b)"
run isoflaw-supp3-c-gemma sh -c "$(rounds $D/results-c-gemma.jsonl gemma-4-31b-it gemma-4-26b-a4b-it)"
nohup sh bench/essence/supp3_guard.sh >> bench/essence/supp3-guard.log 2>&1 < /dev/null &
echo $! > logs/supp3-guard.pid
sleep 25
date
docker ps --format '{{.Names}}\t{{.Status}}' | grep isoflaw-supp3
for c in isoflaw-supp3-c-qwen isoflaw-supp3-c-gemma; do echo "== $c"; docker logs --tail 3 $c 2>&1 | cut -c1-300; done
tail -2 bench/essence/supp3-guard.log
