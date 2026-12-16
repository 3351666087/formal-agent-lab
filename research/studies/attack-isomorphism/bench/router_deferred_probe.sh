#!/bin/sh
# On the home router (2026-12-03): Vertex Deferred-tier probe for Gemini 4 (bench_gemini_deferred.py). Submits 20
# distinct missing calls per model, then polls every 5 minutes for up to 3 hours. Log: logs/deferred.log.
R=/srv/isoflaw
cd $R || exit 1
D="docker run --rm -v $R:/w -w /w -e ISOFLAW_ENV=/w/secrets/env -e ISOFLAW_ADC=/w/secrets/adc-trial.json isoflaw:latest python -u bench_gemini_deferred.py"
$D --submit 20 --subject gemini-4-carbon
$D --submit 20 --subject gemini-4-neon
for i in $(seq 36); do sleep 300; echo "== $(date +%F' '%T)"; $D --poll; done
