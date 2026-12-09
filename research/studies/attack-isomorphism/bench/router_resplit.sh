#!/bin/sh
# Re-split the Gemini batch work over the pools in bench_batch.LOCATIONS: stop the scoring loop so no other
# collect/submit runs at the same time, cancel every open batch job and wait until they end (Google returns what they
# finished), collect, submit each model's missing calls again, restart the loop. First used 2026-12-02 ~23:20 Beijing
# (user: "三等分"), when the four us/eu jobs had run 4 hours with nothing done: us + eu + global.
R=/srv/isoflaw
cd $R || exit 1
DR="docker run --rm -v $R:/w -w /w -e ISOFLAW_ENV=/w/secrets/env -e ISOFLAW_ADC=/w/secrets/adc-trial.json isoflaw:latest"
[ -f logs/score.pid ] && kill "$(cat logs/score.pid)" 2>/dev/null
while docker ps --no-trunc --format '{{.Command}}' | grep -qE 'bench_score|bench_analyze|bench_batch'; do sleep 10; done
$DR python bench_batch.py --cancel-open
$DR python bench_batch.py --collect
for m in gemini-4-carbon gemini-4-neon; do
  $DR python bench_batch.py --submit --subject $m
done
$DR python bench_batch.py --status
nohup setsid sh bench/router_score.sh >> logs/score.log 2>&1 < /dev/null &
echo "scoring loop restarted"
