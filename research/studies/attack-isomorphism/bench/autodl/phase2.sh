#!/bin/sh
# Once the main run is over, every server stops and three long-context servers start, so the redraw of cut-off answers
# has the whole card. The redraw pass running then is stopped first and starts again afterwards with workers for all
# three servers; the draws it had in flight are lost (a few minutes of work) and are drawn again. The servers are
# started fresh because a llama.cpp server whose requests were cancelled saves every idle slot to its prompt cache
# before each new request and takes minutes to fill its slots again (seen 2026-12-06).
R=/root/autodl-tmp
cd $R || exit 1
PY=/root/miniconda3/bin/python
L=$R/logs/phase2.log
while [ ! -f logs/MAIN_DONE ]; do sleep 60; done
[ -f logs/EXTEND_DONE ] && exit 0
touch logs/EXTEND_HOLD logs/EXTEND_RESTART
kill "$(cat logs/extend.pid)" 2>/dev/null || rm -f logs/EXTEND_RESTART
sleep 3
for f in logs/lb-main.pid logs/lb-ext.pid logs/server-*.pid; do kill "$(cat $f)" 2>/dev/null; done
t=0
while pgrep -x llama-server > /dev/null && [ $t -lt 120 ]; do sleep 3; t=$((t + 3)); done
echo "$(date +%T) all servers stopped: $(nvidia-smi --query-gpu=memory.used --format=csv,noheader)" >> $L
B=""
: > logs/layout
for p in 8080 8081 8083; do
  echo "$p 37 34816" >> logs/layout
  setsid nohup sh isoflaw/autodl/serve.sh $p 37 34816 > logs/server-$p.log 2>&1 < /dev/null &
  B="$B 127.0.0.1:$p:37"
done
setsid nohup $PY -u isoflaw/autodl/lb.py 8090 $B > logs/lb-ext.log 2>&1 < /dev/null &
echo $! > logs/lb-ext.pid
t=0
for p in 8080 8081 8083; do
  until curl -sf -m 5 http://127.0.0.1:$p/health > /dev/null; do
    t=$((t + 5))
    # the redraw goes on with the servers that are up; watchdog.sh keeps starting the others
    [ $t -gt 600 ] && { echo "$(date +%T) server $p not healthy after 10 minutes" >> $L; break 2; }
    sleep 5
  done
done
echo 111 > logs/extend-workers
sleep 2
rm -f logs/EXTEND_HOLD
echo "$(date +%T) redraw now on three long-context servers, 111 workers: $(nvidia-smi --query-gpu=memory.used --format=csv,noheader)" >> $L
