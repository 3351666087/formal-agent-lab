#!/bin/sh
# supplement.sh: Gemma 4 12B's answers for the BS supplement (bench/analysis-plan.md, Amendment 2026-12-07 H) on the
# rented card, once the block's own run there is over (logs/ALL_DONE). The steps are the block's: the main run at the
# 6,144-token cap on servers with 8,192 tokens per slot, then the redraw of cut-off answers on three long-context
# servers (run_main.sh, phase2.sh, extend_loop.sh, watchdog.sh and finish.sh, all unchanged). ISOFLAW_PART=s+ selects
# the supplement's cells, the positive control included. Log: logs/supplement.log; the end is a new logs/ALL_DONE.
R=/root/autodl-tmp
cd $R || exit 1
PY=/root/miniconda3/bin/python
L=$R/logs/supplement.log
while [ ! -f logs/ALL_DONE ]; do sleep 30; done
# the block's helpers end by themselves once EXTEND_DONE exists, and finish.sh stops the servers
t=0
while pgrep -f "autodl/(watchdog|finish|extend_loop|phase2)\.sh" > /dev/null || pgrep -x llama-server > /dev/null; do
  sleep 5
  t=$((t + 5))
  [ $t -gt 300 ] && { echo "$(date +%T) the block's helpers or servers are still up after 5 minutes; not started" >> $L; exit 1; }
done
cp -p isoflaw/bench/results-gemma-4-12b-it.jsonl isoflaw/bench/results-gemma-4-12b-it.block-done.jsonl
cp -p isoflaw/bench/extend-log.jsonl isoflaw/bench/extend-log.block-done.jsonl
for f in MAIN_DONE EXTEND_DONE ALL_DONE; do mv logs/$f logs/$f.block; done
rm -f logs/extend.pid logs/EXTEND_RESTART logs/lb-ext.pid logs/lb-main.pid logs/server-*.pid
touch logs/EXTEND_HOLD   # no redraw pass until phase2.sh has the long-context servers up
B=""
: > logs/layout
for p in 8082 8084 8085; do
  echo "$p 28 8192" >> logs/layout
  setsid nohup sh isoflaw/autodl/serve.sh $p 28 8192 > logs/server-$p.log 2>&1 < /dev/null &
  B="$B 127.0.0.1:$p:28"
done
setsid nohup $PY -u isoflaw/autodl/lb.py 8100 $B > logs/lb-main.log 2>&1 < /dev/null &
echo $! > logs/lb-main.pid
for p in 8082 8084 8085; do
  t=0
  until curl -sf -m 5 http://127.0.0.1:$p/health > /dev/null; do
    sleep 5
    t=$((t + 5))
    [ $t -gt 600 ] && { echo "$(date +%T) server $p not healthy after 10 minutes; not started" >> $L; exit 1; }
  done
done
echo "$(date +%T) main-run servers healthy: $(nvidia-smi --query-gpu=memory.used --format=csv,noheader)" >> $L
setsid nohup sh isoflaw/autodl/watchdog.sh > logs/watchdog.out 2>&1 < /dev/null &
setsid nohup sh isoflaw/autodl/phase2.sh > logs/phase2.out 2>&1 < /dev/null &
setsid nohup sh isoflaw/autodl/extend_loop.sh > logs/extend-loop.out 2>&1 < /dev/null &
setsid nohup sh isoflaw/autodl/finish.sh > logs/finish.out 2>&1 < /dev/null &
export ISOFLAW_PART=s+
sh isoflaw/autodl/run_main.sh 84
echo "$(date +%T) supplement: main run over; the redraw follows" >> $L
