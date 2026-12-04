#!/bin/sh
# On the home router: switch Gemini 4 Carbon from the trial Vertex project to the paid Gemini API key (first Google
# account) and restart the API runner with 16 Carbon workers. Run only after that account has been topped up.
R=/srv/isoflaw
grep -q '^GEMINI_CARBON_ROUTE=' $R/secrets/env || echo 'GEMINI_CARBON_ROUTE=aistudio' >> $R/secrets/env
docker rm -f isoflaw-api >/dev/null 2>&1
docker run -d --name isoflaw-api --restart on-failure:20 \
  -v $R:/w -w /w -e ISOFLAW_ENV=/w/secrets/env -e ISOFLAW_ADC=/w/secrets/adc-trial.json -e PYTHONUNBUFFERED=1 -e CARBON_WORKERS=16 \
  isoflaw:latest python bench_run.py --subjects gemini-4-carbon gemma-4-31b-it gemma-4-26b-a4b-it \
  qwen3.8-27b qwen3.6-27b qwen3.5-27b qwen3.6-35b-a3b qwen3.5-35b-a3b deepseek-r1-distill-qwen-1.5b >/dev/null
echo "Gemini Carbon now on the Gemini API key; runner restarted"
