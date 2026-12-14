#!/bin/sh
# Copy the second supplement's result files (Amendment 2026-12-14 I) from the home router into bench/essence/data2/.
# They stay out of bench/essence/data/, which bench_essence_analyze.py reads whole. Safe to repeat.
cd "$(dirname "$0")/../.." || exit 1
D=bench/essence/data2
mkdir -p $D
for f in results-x-qwen-open results-x-qwen4-max results-x-gemma results-x-gemini results-think-qwen-open results-think-qwen4-max results-think-gemma results-x-r1-1.5b; do
  for try in 1 2 3; do
    if ssh -F bench/sshproxy/ssh_config docker-final "gzip -c /srv/isoflaw/bench/essence/supp2/$f.jsonl" 2>/dev/null | gunzip > $D/.tmp 2>/dev/null && [ -s $D/.tmp ]; then mv $D/.tmp $D/router-$f.jsonl; break; fi
    sleep 2
  done
done
rm -f $D/.tmp
wc -l $D/*.jsonl
