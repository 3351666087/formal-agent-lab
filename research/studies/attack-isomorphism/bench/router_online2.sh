#!/bin/sh
# On the home router, 2026-12-03 ~18:35 Beijing (user: "我允许贵的调用方式来提高成功率，多贵都可以，能用赠金就行"):
# Standard PayGo direct calls for one Gemini 4 model on the eu multi-region endpoint of vocal-lead (second trial
# account; its credit pays). A probe at 18:20 got 5 of 6 calls through on eu, none on global or us, none at Priority.
# bench_gemini_online.py works from the front of the breadth-first queue, skips calls the Deferred runner has open,
# backs off on 429, and stops at BUDGET dollars of its own estimate (multi-region price, ~10% over global) or when every
# cell is answered. Restarts after a crash. Usage: sh bench/router_online2.sh gemini-4-neon [WORKERS] [BUDGET]
# Log: logs/online2-<model>.log. Stop: kill $(cat logs/online2-<model>.pid); docker stop isoflaw-online2-<model>
M=$1; W=${2:-4}; BUDGET=${3:-100}
R=/srv/isoflaw
cd $R || exit 1
echo $$ > logs/online2-$M.pid
while :; do
  docker run --rm --name isoflaw-online2-$M -v $R:/w -w /w -e ISOFLAW_ENV=/w/secrets/env-trial2 \
    -e ISOFLAW_ADC=/w/secrets/adc-trial2.json -e VERTEX_DEFERRED_JOBS=bench/deferred-jobs-trial2.json \
    -e GEMINI_ONLINE_LOC=eu isoflaw:latest \
    python -u bench_gemini_online.py --subject $M --workers $W --budget $BUDGET && break
  echo "$(date +%F' '%T) runner stopped with an error; restarting in 60 s"
  sleep 60
done
rm -f logs/online2-$M.pid
echo "$(date +%F' '%T) runner finished"
