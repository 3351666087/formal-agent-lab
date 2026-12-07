#!/bin/sh
# Waits until the redraw is over, writes a summary to logs/ALL_DONE, and powers the machine off only if the file
# logs/AUTO_SHUTDOWN exists (the results stay on the data disk, /root/autodl-tmp/isoflaw/bench/).
R=/root/autodl-tmp
cd $R || exit 1
while [ ! -f logs/EXTEND_DONE ]; do sleep 60; done
{
  date
  tail -2 logs/main-gemma.log
  tail -3 logs/extend-gemma.log
  wc -l isoflaw/bench/results-gemma-4-12b-it.jsonl isoflaw/bench/extend-log.jsonl
} > logs/ALL_DONE 2>&1
for f in logs/lb-main.pid logs/lb-ext.pid logs/server-*.pid; do kill "$(cat $f)" 2>/dev/null; done
sleep 20
[ -f logs/AUTO_SHUTDOWN ] && /usr/bin/shutdown
