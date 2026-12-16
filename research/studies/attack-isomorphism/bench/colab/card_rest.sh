#!/bin/sh
# card_rest.sh <model>: after the card's answer round has ended, draw the model's other rounds here too (run_model.sh
# without ISO_REP draws every answer that is still missing, then redraws their cut-off answers).
R=${ISO_ROOT:-/root/iso}; S=$1
cd $R || exit 1
L=$R/logs/run-all.log
until [ -f logs/ALL_DONE ]; do sleep 2; done
while pgrep -f "sh run_model.sh" > /dev/null; do sleep 5; done
rm -f logs/ALL_DONE
echo "$(date +%T) $S: the other answer rounds are drawn on this card too; starting" >> $L
sh run_model.sh $(grep "^$S " models-big.txt) < /dev/null
rc=$?
echo "$(date +%T) $S all rounds: ended rc=$rc" >> $L
[ $rc = 0 ] && touch logs/DONE-$S
{ date; cat $L; wc -l isoflaw/bench/results-*.jsonl isoflaw/bench/extend-log.jsonl; } > logs/ALL_DONE 2>&1
