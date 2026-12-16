#!/bin/sh
# On the home router: the Gemini batch cancel-and-resubmit cycle (bench_batch.cycle; user's design, 2026-12-03 00:00
# Beijing). Every 5 minutes: log each open job's count, cancel a job whose count has stopped rising for 15 minutes or
# that has done nothing for an hour, collect what ended, resubmit the rest. Owns all batch work (router_score.sh no
# longer collects or submits). Log: logs/batch-cycle.log. Stop with: kill $(cat /srv/isoflaw/logs/batch-cycle.pid)
R=/srv/isoflaw
cd $R || exit 1
echo $$ > logs/batch-cycle.pid
while :; do
  echo "== $(date +%F' '%T)"
  docker run --rm -v $R:/w -w /w -e ISOFLAW_ENV=/w/secrets/env -e ISOFLAW_ADC=/w/secrets/adc-trial.json isoflaw:latest python bench_batch.py --cycle
  sleep 300
done
