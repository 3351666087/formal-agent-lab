#!/bin/sh
# On the home router (2026-12-03 afternoon): the Vertex Deferred-tier channel on the user's second trial account
# (user: "我又开了一个GCP账户…咱们这次别被封了…是不是只走Deferred更好"). The first account's main project was suspended
# that morning, so this one uses only the two projects already on its trial billing account (secrets/env-trial2:
# VERTEX_TRIAL_PROJECT and VERTEX_DEFERRED_PROJECTS; the user: "3个是不是就差不多"), with at most 10 calls open per
# project (the concurrency quota, so creations are not refused over and over).
# No direct calls, no quota requests. State: bench/deferred-jobs-trial2.json. Log: logs/deferred2.log.
# Stopped 16:24 (user: "deferred可以停"); restarted 18:2x after a 10-call probe on vocal-lead (e-glazing is suspended
# and excluded) all finished in 2-4 minutes (user: "好像拿到了9条"). Since then it takes calls that open batch jobs also
# hold (no BATCH_JOBS env): every missing call sits in a batch job, and if both answer, the extra answer fills the cell's
# next repetition. bench_harvest.py leaves calls with an open Deferred call out of new batch jobs. Calls come from the
# front of the queue (DEFERRED_ORDER=front, cells with no answer first), polled every GAP seconds.
# Stop with: kill $(cat /srv/isoflaw/logs/deferred2.pid); docker stop isoflaw-deferred2
R=/srv/isoflaw
TARGET=${TARGET:-10}
GAP=${GAP:-60}
cd $R || exit 1
echo $$ > logs/deferred2.pid
while :; do
  docker run --rm --name isoflaw-deferred2 -v $R:/w -w /w -e ISOFLAW_ENV=/w/secrets/env-trial2 \
    -e ISOFLAW_ADC=/w/secrets/adc-trial2.json -e VERTEX_DEFERRED_JOBS=bench/deferred-jobs-trial2.json \
    -e DEFERRED_ORDER=front \
    isoflaw:latest python -u bench_gemini_deferred.py --run --target $TARGET --gap $GAP && break
  echo "$(date +%F' '%T) runner stopped with an error; restarting in 5 min"
  sleep 300
done
