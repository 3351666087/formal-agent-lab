#!/bin/sh
# On the home router: start the API models' runs of the BS supplement (bench/analysis-plan.md, Amendment 2026-12-07 H).
# Paid models send every cell's answer 0, then answer 1, then answer 2, twice over (the second time only what failed),
# so that a balance that runs out leaves whole answer rounds. No spending cap and no guard this time (user,
# 2026-12-07). The models whose calls are not billed also run the positive control (ISOFLAW_PART=s+).
#   ssh docker-final 'sh -s' < bench/router_supplement.sh
R=/srv/isoflaw
cd $R || exit 1
run() {  # run <container name> <ISOFLAW_PART or "-"> <command>
  name=$1; part=$2; shift 2
  docker rm -f "$name" > /dev/null 2>&1
  if [ "$part" = "-" ]; then
    docker run -d --name "$name" --restart on-failure -v $R:/w -w /w -e ISOFLAW_ENV=/w/secrets/env isoflaw:latest "$@"
  else
    docker run -d --name "$name" --restart on-failure -v $R:/w -w /w -e ISOFLAW_ENV=/w/secrets/env \
      -e ISOFLAW_BLOCK=essence -e ISOFLAW_PART="$part" isoflaw:latest "$@"
  fi
}
rounds() {  # rounds <results file> <subjects...>: the shell command that sends the three answer rounds, twice
  out=$1; shift
  echo "for p in 1 2; do for r in 0 1 2; do python -u bench_run.py --subjects $* --rep \$r --out $out; done; done"
}
run isoflaw-supp-gemini - python -u bench_essence_gemini_batch.py --supplement --chunk 400 --tries 3
run isoflaw-supp-qwen-open s sh -c "$(rounds bench/essence/results-qwen-open.jsonl qwen3.5-27b qwen3.8-27b qwen3.6-35b-a3b qwen3.5-35b-a3b qwen3.6-27b)"
run isoflaw-supp-q4max s sh -c "$(rounds bench/essence/results-qwen4-max.jsonl qwen4-max)"
run isoflaw-supp-r1 s+ python -u bench_run.py --subjects deepseek-r1-distill-qwen-1.5b --out bench/essence/results-r1-1.5b.jsonl
run isoflaw-supp-gemma s+ python -u bench_run.py --subjects gemma-4-31b-it gemma-4-26b-a4b-it
sleep 20
date
docker ps --format '{{.Names}}\t{{.Status}}' | grep isoflaw-supp
for c in isoflaw-supp-gemini isoflaw-supp-qwen-open isoflaw-supp-q4max isoflaw-supp-r1 isoflaw-supp-gemma; do echo "== $c"; docker logs --tail 3 $c 2>&1 | cut -c1-300; done
