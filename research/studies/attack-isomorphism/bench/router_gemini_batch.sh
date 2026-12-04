#!/bin/sh
# On the home router: restart the API runner without Gemini, restart the scoring loop (it collects batch results),
# and submit every missing Gemini 4 Carbon call as one Vertex batch job.
R=/srv/isoflaw
sh $R/bench/router_run.sh
sh $R/bench/router_start_scoring.sh
docker run --rm -v $R:/w -w /w -e ISOFLAW_ENV=/w/secrets/env -e ISOFLAW_ADC=/w/secrets/adc-trial.json isoflaw:latest python bench_batch.py --submit
