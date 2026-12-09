#!/bin/sh
# phi4_next.sh: once this card's share of Granite 4.2 8B's redraw is over (logs/BLOCK_ALL_DONE), run Phi-4's supplement
# with llama-server's own fitting step switched off (--fit off). With the step on, the server aborts on this card
# while it fits (ggml_backend_sched_split_graph, in common_fit_params; logs/phi4-probe-try1.log). The step only
# adjusts arguments that are not set; the number of layers on the card and the context size are set, so the answers
# are drawn as on the cluster. One try; the server's log is kept. Log: logs/phi4-next.log; the end is
# logs/PHI4_NEXT_DONE, which holds the return code.
R=/root/autodl-tmp
cd $R || exit 1
L=$R/logs/phi4-next.log
while [ ! -f logs/BLOCK_ALL_DONE ]; do sleep 10; done
t=0
while pgrep -x llama-server > /dev/null && [ $t -lt 300 ]; do sleep 5; t=$((t + 5)); done
echo "$(date +%T) phi-4 with --fit off: starting" >> $L
sh isoflaw/autodl/supp_model.sh phi-4 8192 16384 --jinja --fit off < /dev/null
rc=$?
cp logs/server-8079.log logs/phi4-probe-fitoff.log 2>/dev/null
echo "$(date +%T) phi-4 with --fit off: rc=$rc" >> $L
[ $rc -eq 0 ] && touch logs/DONE-phi-4
echo $rc > logs/PHI4_NEXT_DONE
