#!/bin/sh
# On the home router: the paid models' positive control of the BS supplement (bench/analysis-plan.md, Amendment
# 2026-12-07 H and its note of 14:05 that day): W on wording BS, orig, 69 cells, 3 answers, for the six Qwen models on
# Bailian and the two Gemini models. The rule of Amendment H asked for it and the user approved its cost. As in the
# supplement, every cell's answer 0 goes out first, then answer 1, then answer 2 (twice over on Bailian, the second
# time only what failed), so that a balance that runs out leaves whole answer rounds. The cells that already have
# answers are not sent again.
#   ssh docker-final 'sh -s' < bench/router_control.sh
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
run isoflaw-ctrl-gemini - python -u bench_essence_gemini_batch.py --supplement --control --chunk 400 --tries 3
run isoflaw-ctrl-qwen-open s+ sh -c "$(rounds bench/essence/results-qwen-open.jsonl qwen3.5-27b qwen3.8-27b qwen3.6-35b-a3b qwen3.5-35b-a3b qwen3.6-27b)"
run isoflaw-ctrl-q4max s+ sh -c "$(rounds bench/essence/results-qwen4-max.jsonl qwen4-max)"
sleep 20
date
docker ps --format '{{.Names}}\t{{.Status}}' | grep isoflaw-ctrl
for c in isoflaw-ctrl-gemini isoflaw-ctrl-qwen-open isoflaw-ctrl-q4max; do echo "== $c"; docker logs --tail 3 $c 2>&1 | cut -c1-300; done
