#!/bin/sh
# On the home router (2026-12-03 ~18:40 Beijing; user: "你现在赶紧全停掉，然后开跑AI Studio"): send every missing
# Gemini 4 Carbon and Neon call to the AI Studio Batch API on the user's own key, collect each job as it ends, and
# resend what is still missing up to 3 times while the collected jobs cost under $120 (prepaid balance $129.49 after
# the 12-03 top-up). See bench_gemini_aistudio_batch.py. A crash restarts it after a minute; jobs already sent are
# skipped. Log: logs/aistudio-batch.log. Stop: kill $(cat logs/aistudio-all.pid); docker stop isoflaw-aistudio
R=/srv/isoflaw
cd $R || exit 1
echo $$ > logs/aistudio-all.pid
while :; do
  docker run --rm --name isoflaw-aistudio -v $R:/w -w /w -e ISOFLAW_ENV=/w/secrets/env-trial2 \
    -e ISOFLAW_ADC=/w/secrets/adc-trial2.json -e BATCH_JOBS=bench/batch-jobs-trial2.json \
    -e VERTEX_DEFERRED_JOBS=bench/deferred-jobs-trial2.json \
    isoflaw:latest python -u bench_gemini_aistudio_batch.py --submit-all --watch --chunk 400 --budget 120 --refills 3
  rc=$?
  echo "$(date +%F' '%T) aistudio runner exited with $rc"
  [ $rc -eq 0 ] && break
  sleep 60
done
rm -f logs/aistudio-all.pid
