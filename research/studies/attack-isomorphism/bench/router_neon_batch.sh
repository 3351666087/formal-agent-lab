#!/bin/sh
# On the home router: submit every missing Gemini 4 Neon call as one Vertex batch job (collected by the scoring loop).
R=/srv/isoflaw
docker run --rm -v $R:/w -w /w -e ISOFLAW_ENV=/w/secrets/env -e ISOFLAW_ADC=/w/secrets/adc-trial.json isoflaw:latest python bench_batch.py --submit --subject gemini-4-neon
