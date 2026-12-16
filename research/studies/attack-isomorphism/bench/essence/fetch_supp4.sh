#!/bin/sh
# Copy the result files of the fresh draw of the BN baseline (Amendment 2026-12-15 K) from the home router into
# bench/essence/data4/. They stay out of data/, data2/ and data3/, which the earlier analyses read whole. Safe to repeat.
cd "$(dirname "$0")/../.." || exit 1
D=bench/essence/data4
mkdir -p $D
for f in results-b-qwen-open results-b-gemma; do
  for try in 1 2 3; do
    if ssh -F bench/sshproxy/ssh_config docker-final "gzip -c /srv/isoflaw/bench/essence/supp4/$f.jsonl" 2>/dev/null | gunzip > $D/.tmp 2>/dev/null && [ -s $D/.tmp ]; then mv $D/.tmp $D/router-$f.jsonl; break; fi
    sleep 2
  done
done
rm -f $D/.tmp
wc -l $D/*.jsonl
