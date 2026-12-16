#!/bin/sh
# Copy the third supplement's result files (Amendment 2026-12-14 J) from the home router into bench/essence/data3/.
# They stay out of bench/essence/data/ and data2/, which the earlier analyses read whole. Safe to repeat.
cd "$(dirname "$0")/../.." || exit 1
D=bench/essence/data3
mkdir -p $D
for f in results-c-qwen-open results-c-gemma; do
  for try in 1 2 3; do
    if ssh -F bench/sshproxy/ssh_config docker-final "gzip -c /srv/isoflaw/bench/essence/supp3/$f.jsonl" 2>/dev/null | gunzip > $D/.tmp 2>/dev/null && [ -s $D/.tmp ]; then mv $D/.tmp $D/router-$f.jsonl; break; fi
    sleep 2
  done
done
rm -f $D/.tmp
wc -l $D/*.jsonl
