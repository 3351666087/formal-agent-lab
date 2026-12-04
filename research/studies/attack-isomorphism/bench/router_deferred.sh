#!/bin/sh
# On the home router (2026-12-03): the Vertex Deferred-tier channel for Gemini 4 Carbon and Neon
# (bench_gemini_deferred.py --run): every 2 minutes collect finished calls, then keep about 16 open, models taking
# turns (the project quota allows 10 concurrent generations; extra creations get HTTP 429 and are not billed).
# Half the standard price, paid from the trial credit. Restarts after a crash. Log: logs/deferred.log.
# Stop with: kill $(cat /srv/isoflaw/logs/deferred.pid); docker stop isoflaw-deferred
R=/srv/isoflaw
cd $R || exit 1
echo $$ > logs/deferred.pid
while :; do
  docker run --rm --name isoflaw-deferred -v $R:/w -w /w -e ISOFLAW_ENV=/w/secrets/env \
    -e ISOFLAW_ADC=/w/secrets/adc-trial.json isoflaw:latest python -u bench_gemini_deferred.py --run --target 16 && break
  echo "$(date +%F' '%T) runner stopped with an error; restarting in 60 s"
  sleep 60
done
