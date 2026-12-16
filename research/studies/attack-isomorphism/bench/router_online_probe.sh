#!/bin/sh
# On the home router, 2026-12-03 ~18:30 Beijing (user: "我允许贵的调用方式来提高成功率，多贵都可以，能用赠金就行"):
# one small round of dearer direct calls on vocal-lead (second trial account), to see which channel answers now.
# Per model: 3 Standard calls on each of global, us and eu, then 3 Priority calls on global; 3 at a time, no retries,
# one configuration after another. Log: logs/online-probe.log.
R=/srv/isoflaw
cd $R || exit 1
DR="docker run --rm -v $R:/w -w /w -e ISOFLAW_ENV=/w/secrets/env-trial2 -e ISOFLAW_ADC=/w/secrets/adc-trial2.json isoflaw:latest"
for m in gemini-4-neon gemini-4-carbon; do
  for cfg in "standard global" "standard us" "standard eu" "priority global"; do
    set -- $cfg
    $DR python -u bench_gemini_priority_probe.py --subject $m --n 3 --workers 3 --tier $1 --loc $2 2>&1 | grep -v "^cells"
  done
done
echo "$(date +%F' '%T) probe round finished"
