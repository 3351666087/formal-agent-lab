#!/bin/sh
# redraw_block.sh <model> <tokens of context per slot> <chat flags...>
# A rented card's share of a small model's redraw of cut-off block answers (bench/analysis-plan.md, note of 2026-12-07
# on sharing the redraw). The card runs nothing else. It starts three long-context servers for the model
# (supp_serve.sh: the cluster's build, weights file, flags and tokens of context per slot; the number of slots is
# fitted to the card), waits for the rows the cluster handed over ($D/bench/results-<model>.jsonl), then runs
# bench_extend.py unchanged on them in passes until none is left (at most six passes; the cluster's three, plus room
# for rows handed over later, which a running pass does not see). While $D/bench/MORE-<model> exists the script waits
# for further rows and does not end. Log: logs/redraw-<model>.log; the end is logs/REDRAW_DONE-<model>.
R=/root/autodl-tmp
cd $R || exit 1
S=$1; LC=$2; shift 2
FLAGS="$*"
D=${IDIR:-isoflaw-block}
PY=/root/miniconda3/bin/python
L=$R/logs/redraw-$S.log
BUDGET=90000   # MiB of the card's 97,887 for the three servers
PORTS="8080 8081 8083"
export ISOFLAW_BLOCK=essence

say() { echo "$(date +%T) $*" >> $L; }
used() { nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits; }
serve() {  # port slots tokens-per-slot
  setsid nohup sh isoflaw/autodl/supp_serve.sh $S "$1" "$2" "$3" $FLAGS > logs/server-$1.log 2>&1 < /dev/null &
}
wait_healthy() {  # port seconds
  t=0
  sleep 2
  until curl -sf -m 5 http://127.0.0.1:$1/health > /dev/null; do
    kill -0 "$(cat logs/server-$1.pid 2>/dev/null)" 2>/dev/null || return 1   # the server ended
    sleep 3
    t=$((t + 3))
    [ $t -gt "$2" ] && return 1
  done
  return 0
}
stop_all() {
  for f in logs/lb.pid logs/server-*.pid; do
    [ -f $f ] && kill "$(cat $f)" 2>/dev/null
    rm -f $f
  done
  t=0
  while pgrep -x llama-server > /dev/null && [ $t -lt 90 ]; do sleep 3; t=$((t + 3)); done
  if pgrep -x llama-server > /dev/null; then pkill -9 -x llama-server; sleep 5; fi
}
fit() {  # tokens-per-slot, most slots per server -> slots per server for three servers (0: no server came up)
  for k in 1 2; do
    serve 8079 $k "$1"
    if ! wait_healthy 8079 600; then stop_all; echo 0; return; fi
    sleep 3
    eval "m$k=$(used)"
    stop_all
  done
  slot=$((m2 - m1))
  [ $slot -lt 1 ] && slot=1
  n=$(( (BUDGET / 3 - (m1 - slot)) / slot ))
  [ $n -gt "$2" ] && n=$2
  say "fit at $1 tokens per slot: one slot $slot MiB, server without slots $((m1 - slot)) MiB -> $n slots per server"
  echo $n
}
ensure() {  # slots: start again any server that is gone
  for p in $PORTS; do
    if ! kill -0 "$(cat logs/server-$p.pid 2>/dev/null)" 2>/dev/null; then
      say "server $p gone; starting it again"
      serve $p "$1" $LC
      wait_healthy $p 900
    fi
  done
}
cut() { (cd $D && $PY bench_extend.py --subject $S --dry | sed -n 's/^to extend: //p'); }

rm -f logs/REDRAW_DONE-$S
stop_all
n=$(fit $LC 37)
[ "$n" -lt 1 ] && { say "no server came up; stopped"; exit 1; }
B=""
for p in $PORTS; do
  serve $p $n $LC
  B="$B 127.0.0.1:$p:$n"
done
setsid nohup $PY -u isoflaw/autodl/lb.py 8090 $B > logs/lb.log 2>&1 < /dev/null &
echo $! > logs/lb.pid
for p in $PORTS; do
  wait_healthy $p 900 || { say "server $p did not come up; stopped"; stop_all; exit 1; }
done
say "servers up ($PORTS), $n slots each at $LC tokens: $(used) MiB; waiting for the cluster's rows"
while [ ! -f $D/bench/results-$S.jsonl ]; do sleep 5; done
( while [ ! -f logs/REDRAW_DONE-$S ]; do sleep 60; [ -f logs/REDRAW_DONE-$S ] || ensure $n; done ) &
a=0
while :; do
  e=$(cut)
  if [ "${e:-0}" -gt 0 ]; then
    a=$((a + 1))
    [ $a -gt 6 ] && { say "six passes run; $e left"; break; }
    say "pass $a: to redraw $e"
    (cd $D && $PY -u bench_extend.py --subject $S --workers $((3 * n)) >> $L 2>&1)
  elif [ -f $D/bench/MORE-$S ]; then
    sleep 20   # more rows are to come from the cluster
  else
    break
  fi
done
e=$(cut)
touch logs/REDRAW_DONE-$S
stop_all
say "REDRAW_DONE cut-off answers left ${e:-?}, rows $(wc -l < $D/bench/results-$S.jsonl)"
