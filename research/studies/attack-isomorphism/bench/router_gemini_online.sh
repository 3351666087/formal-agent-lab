#!/bin/sh
# On the home router (2026-12-03, user: "Do both"): direct Gemini 4 Carbon calls on Vertex global next to the batch
# cycle (bench_gemini_online.py: 4 workers, stops at $120 of its own estimated spend or when every cell is answered).
# Restarts after a crash; stops for good when the runner exits normally. Log: logs/gemini-online.log.
# Stop with: kill $(cat /srv/isoflaw/logs/gemini-online.pid); docker stop isoflaw-gemini-online
R=/srv/isoflaw
cd $R || exit 1
echo $$ > logs/gemini-online.pid
while :; do
  docker run --rm --name isoflaw-gemini-online -v $R:/w -w /w -e ISOFLAW_ENV=/w/secrets/env \
    -e ISOFLAW_ADC=/w/secrets/adc-trial.json isoflaw:latest \
    python -u bench_gemini_online.py --subject gemini-4-carbon --workers 4 --budget 120 && break
  echo "$(date +%F' '%T) runner stopped with an error; restarting in 60 s"
  sleep 60
done
echo "$(date +%F' '%T) runner finished"
