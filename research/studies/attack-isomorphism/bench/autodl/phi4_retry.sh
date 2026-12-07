#!/bin/sh
# phi4_retry.sh: on the second rented card, once the seven-model list is through (supp_all.sh, logs/ALL_DONE), run
# Phi-4's supplement again, then the card's share of Granite 4.2 8B's block redraw (block_all.sh).
# Phi-4's first start (14:09:56 on 2026-12-07) ended after 13 seconds: the probe server stopped while starting, so no
# call was sent and no answer exists. The cause is not known: the server's log was overwritten by the next model's
# probe; the same command with -ngl 0 loads the model and listens, and the weights' checksum is the cluster's. The run
# is supp_model.sh unchanged, three tries at most, and each try's probe log is kept (logs/phi4-probe-try<n>.log).
R=/root/autodl-tmp
cd $R || exit 1
L=$R/logs/phi4-retry.log
say() { echo "$(date +%T) $*" >> $L; }
while [ ! -f logs/ALL_DONE ]; do sleep 20; done
t=0
while pgrep -x llama-server > /dev/null && [ $t -lt 300 ]; do sleep 5; t=$((t + 5)); done
for n in 1 2 3; do
  say "try $n"
  sh isoflaw/autodl/supp_model.sh phi-4 8192 16384 --jinja < /dev/null
  rc=$?
  cp logs/server-8079.log logs/phi4-probe-try$n.log 2> /dev/null
  say "try $n: rc=$rc"
  [ $rc -eq 0 ] && { touch logs/DONE-phi-4; break; }
  sleep 30
done
exec sh isoflaw/autodl/block_all.sh
