#!/bin/sh
# next.sh: once Gemma 4 12B's run_model.sh on this card is over, redraw the cut-off answers of the three models whose
# redraw servers could not start (port 8080 is taken on this machine; run_model.sh now uses 8180, 8181, 8183).
cd /content/iso || exit 1
L=logs/run-all.log
say() { echo "$(date +%T) $*" >> $L; }
while pgrep -f 'run_model.sh gemma-4-12b-it' > /dev/null; do sleep 20; done
say "next.sh: gemma-4-12b-it's run on this card is over; redraws on ports 8180.."
while read -r S MC LC NS MAXM MAXL FLAGS; do
  case $S in olmo-3-7b|r1-distill-qwen-7b|llama-3.1-8b) ;; *) continue ;; esac
  sh run_model.sh $S $MC $LC $NS $MAXM $MAXL $FLAGS < /dev/null
  rc=$?
  say "$S: ended rc=$rc"
  [ $rc = 0 ] && touch logs/DONE-$S
done < models.txt
say 'next.sh: over'
