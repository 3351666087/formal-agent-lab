#!/bin/sh
# sync.sh <folder on Google Drive>: every 90 seconds, copy the result files and the text logs there, so that the
# answers outlive this machine. Ends after the copy that follows logs/ALL_DONE.
R=${ISO_ROOT:-/content/iso}
D=$1
cd $R || exit 1
while :; do
  last=0
  [ -f logs/ALL_DONE ] && last=1
  if [ -d /content/drive/MyDrive ]; then
    mkdir -p "$D/logs"
    cp -f isoflaw/bench/results-*.jsonl isoflaw/bench/extend-log.jsonl "$D/" 2> /dev/null
    cp -f logs/*.log logs/DONE-* logs/ALL_DONE logs/NO_MPS "$D/logs/" 2> /dev/null
    date > "$D/last-sync.txt"
  fi
  [ $last = 1 ] && break
  sleep 90
done
