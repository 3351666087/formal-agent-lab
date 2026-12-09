#!/bin/sh
# supp_model.sh <model> <tokens per slot, main run> <tokens per slot, redraw> <chat flags...>
# One small model's answers for the BS supplement (bench/analysis-plan.md, Amendment 2026-12-07 H) on the second rented
# card, which runs nothing else. The steps are the cluster's (bench/cluster_run.py): the main run at the 6,144-token cap
# (bench_run.py unchanged, ISOFLAW_PART=s+: the supplement's cells with the positive control), then the redraw of
# cut-off answers on long-context servers (bench_extend.py unchanged, at most three passes). Three servers behind
# lb.py, as for Gemma 4 12B on the first card. The number of slots per server is fitted to the card from two short test
# starts (one slot, then two: the difference is one slot's memory). Log: logs/supp-<model>.log.
R=/root/autodl-tmp
cd $R || exit 1
S=$1; MC=$2; LC=$3; shift 3
PY=/root/miniconda3/bin/python
L=$R/logs/supp-$S.log
BUDGET=90000   # MiB of the card's 97,887 for the three servers
export ISOFLAW_BLOCK=essence ISOFLAW_PART=s+ ISOFLAW_ENV=$R/isoflaw/no-secrets.env

say() { echo "$(date +%T) $*" >> $L; }
used() { nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits; }
serve() {  # port slots tokens-per-slot
  p=$1; n=$2; c=$3
  setsid nohup sh isoflaw/autodl/supp_serve.sh $S $p $n $c $FLAGS > logs/server-$p.log 2>&1 < /dev/null &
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
  return 0   # without this the function returns the status of the loop's last test, which is 1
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
up() {  # "ports" slots tokens-per-slot listen-port
  B=""
  for p in $1; do
    serve $p "$2" "$3"
    B="$B 127.0.0.1:$p:$2"
  done
  setsid nohup $PY -u isoflaw/autodl/lb.py "$4" $B > logs/lb.log 2>&1 < /dev/null &
  echo $! > logs/lb.pid
  for p in $1; do
    wait_healthy $p 900 || { say "server $p did not come up"; return 1; }
  done
  say "servers up ($1), $2 slots each at $3 tokens: $(used) MiB"
}
ensure() {  # "ports" slots tokens-per-slot: start again any server that is gone
  for p in $1; do
    if ! kill -0 "$(cat logs/server-$p.pid 2>/dev/null)" 2>/dev/null; then
      say "server $p gone; starting it again"
      serve $p "$2" "$3"
      wait_healthy $p 900
    fi
  done
}
missing() { (cd isoflaw && $PY bench_run.py --dry --subjects $S --out bench/results-$S.jsonl | sed -n "s/.*'$S': \([0-9]*\).*/\1/p"); }
cut() { (cd isoflaw && $PY bench_extend.py --subject $S --dry | sed -n 's/^to extend: //p'); }

FLAGS="$*"
stop_all
m=$(missing)
say "main run: missing ${m:-?}"
if [ "$m" != "0" ]; then
  n=$(fit $MC 28)
  [ "$n" -lt 1 ] && { say "no server came up for the main run; stopped"; exit 1; }
  up "8082 8084 8085" $n $MC 8100 || { stop_all; exit 1; }
  failed=0
  while [ $failed -lt 6 ]; do
    ensure "8082 8084 8085" $n $MC
    (cd isoflaw && $PY -u bench_run.py --subjects $S --out bench/results-$S.jsonl --workers $((3 * n)) >> $L 2>&1)
    rc=$?
    m=$(missing)
    say "pass ended rc=$rc missing ${m:-?}"
    [ "$m" = "0" ] && break
    failed=$((failed + 1))
    sleep 30
  done
  stop_all
fi
e=$(cut)
say "cut-off answers to redraw: ${e:-?}"
if [ "${e:-0}" -gt 0 ]; then
  n=$(fit $LC 37)
  [ "$n" -lt 1 ] && { say "no server came up for the redraw; stopped"; exit 1; }
  need=$(( (e + 2) / 3 ))
  [ $n -gt $need ] && n=$need
  up "8080 8081 8083" $n $LC 8090 || { stop_all; exit 1; }
  for a in 1 2 3; do
    ensure "8080 8081 8083" $n $LC
    (cd isoflaw && $PY -u bench_extend.py --subject $S --workers $((3 * n)) >> $L 2>&1)
    e=$(cut)
    say "redraw pass $a left ${e:-?}"
    [ "$e" = "0" ] && break
  done
  stop_all
fi
say "MODEL_DONE missing ${m:-?}, cut-off answers left ${e:-?}, rows $(wc -l < isoflaw/bench/results-$S.jsonl)"
[ "$m" = "0" ]
