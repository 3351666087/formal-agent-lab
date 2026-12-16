#!/bin/sh
# run_model.sh <model> <tokens per slot, main run> <tokens per slot, redraw> <servers> <most slots, main> <most slots, redraw> <chat flags...>
# One small model's answers for wording BX (bench/analysis-plan.md, Amendment 2026-12-14 I; ISOFLAW_PART=x+: patched,
# dangling and the positive control). The steps are bench/autodl/supp_model.sh's, which are the cluster's: the main run
# at the model's token cap (bench_run.py unchanged), then the redraw of cut-off answers on long-context servers
# (bench_extend.py unchanged, at most three passes). <servers> llama.cpp servers behind lb.py; the number of slots per
# server is fitted to the card from two short test starts. Log: logs/run-<model>.log. With ISO_REDRAW_ONLY=1 the main run
# is skipped: the model's file in isoflaw/bench/ was drawn on another machine, and only its cut-off answers are redrawn.
# With ISO_REP=<n> the main run draws answer round n only (bench_run.py --rep n); the redraw then covers that round's rows.
R=${ISO_ROOT:-/content/iso}
cd $R || exit 1
S=$1; MC=$2; LC=$3; NS=$4; MAXM=$5; MAXL=$6; shift 6
PY=python3
L=$R/logs/run-$S.log
TOTAL=$(nvidia-smi --query-gpu=memory.total --format=csv,noheader,nounits | head -1)
BUDGET=$((TOTAL * 92 / 100))
MAINP=$(echo "8082 8084 8085" | cut -d' ' -f1-$NS)
LONGP=$(echo "8180 8181 8183" | cut -d' ' -f1-$NS)
export ISOFLAW_BLOCK=essence ISOFLAW_PART=${ISO_PART:-x+} ISOFLAW_ENV=$R/isoflaw/no-secrets.env

say() { echo "$(date +%T) $*" >> $L; }
used() { nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits | head -1; }
serve() {  # port slots tokens-per-slot
  p=$1; n=$2; c=$3
  setsid nohup sh $R/serve.sh $S $p $n $c $FLAGS > logs/server-$p.log 2>&1 < /dev/null &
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
fit() {  # tokens-per-slot, most slots per server -> slots per server (0: no server came up)
  top=2
  [ "$2" -lt 2 ] && top=1
  for k in $(seq $top); do
    serve 8079 $k "$1"
    if ! wait_healthy 8079 600; then cp logs/server-8079.log logs/probe-failed-$S.log 2>/dev/null; stop_all; echo 0; return; fi
    sleep 3
    eval "m$k=$(used)"
    stop_all
  done
  if [ $top = 1 ]; then  # the list allows one slot per server: no second test start
    n=1
    [ $((m1 * NS)) -gt $BUDGET ] && n=0
    say "fit at $1 tokens per slot: one slot per server by the list; a server with its slot $m1 MiB ($NS servers, budget $BUDGET MiB) -> $n"
    echo $n
    return
  fi
  slot=$((m2 - m1))
  [ $slot -lt 1 ] && slot=1
  n=$(( (BUDGET / NS - (m1 - slot)) / slot ))
  [ $n -gt "$2" ] && n=$2
  say "fit at $1 tokens per slot: one slot $slot MiB, server without slots $((m1 - slot)) MiB -> $n slots per server ($NS servers, budget $BUDGET MiB)"
  echo $n
}
up() {  # "ports" slots tokens-per-slot listen-port
  B=""
  for p in $1; do
    serve $p "$2" "$3"
    B="$B 127.0.0.1:$p:$2"
  done
  setsid nohup $PY -u $R/lb.py "$4" $B > logs/lb.log 2>&1 < /dev/null &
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
REP=${ISO_REP:+--rep $ISO_REP}   # ISO_REP=<n>: this machine draws answer round n only (the runner's own --rep)
# ISO_PLAN="c:0 cd:1 cd:2" (third supplement, bench/analysis-plan.md, Amendment 2026-12-14 J): the main run draws these
# <ISOFLAW_PART>:<answer round> pairs in turn on the same servers (wording BC: answer 0 of every cell, then answers 1
# and 2 of the dangling cells). Without it the main run is one call, as before.
PLAN=${ISO_PLAN:-}
count() { sed -n "s/.*'$S': \([0-9]*\).*/\1/p"; }
missing() {
  if [ -z "$PLAN" ]; then (cd isoflaw && $PY bench_run.py --dry $REP --subjects $S --out bench/results-$S.jsonl | count); return; fi
  tot=0
  for pr in $PLAN; do
    x=$(cd isoflaw && ISOFLAW_PART=${pr%%:*} $PY bench_run.py --dry --rep ${pr##*:} --subjects $S --out bench/results-$S.jsonl | count)
    [ -n "$x" ] || return   # the count could not be read: the caller sees an empty value, not 0
    tot=$((tot + x))
  done
  echo $tot
}
draw() {  # <workers>: one pass of the main run
  if [ -z "$PLAN" ]; then (cd isoflaw && $PY -u bench_run.py $REP --subjects $S --out bench/results-$S.jsonl --workers $1 >> $L 2>&1); return; fi
  for pr in $PLAN; do
    (cd isoflaw && ISOFLAW_PART=${pr%%:*} $PY -u bench_run.py --rep ${pr##*:} --subjects $S --out bench/results-$S.jsonl --workers $1 >> $L 2>&1)
  done
}
cut() { (cd isoflaw && $PY bench_extend.py --subject $S --dry | sed -n 's/^to extend: //p'); }

FLAGS="$*"
stop_all
if [ "${ISO_REDRAW_ONLY:-0}" = 1 ]; then  # this machine only redraws: the main run's answers were drawn on another one
  m=0
  say "redraw only: the main run's file was drawn on another machine ($(wc -l < isoflaw/bench/results-$S.jsonl) rows here)"
else
  m=$(missing)
  say "main run: missing ${m:-?}"
fi
if [ "$m" != "0" ]; then
  n=$(fit $MC $MAXM)
  [ "${n:-0}" -lt 1 ] && { say "no server came up for the main run; stopped"; exit 1; }
  up "$MAINP" $n $MC 8100 || { stop_all; exit 1; }
  failed=0
  while [ $failed -lt 6 ]; do
    ensure "$MAINP" $n $MC
    draw $((NS * n))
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
  n=$(fit $LC $MAXL)
  [ "${n:-0}" -lt 1 ] && { say "no server came up for the redraw; stopped"; exit 1; }
  need=$(( (e + NS - 1) / NS ))
  [ $n -gt $need ] && n=$need
  up "$LONGP" $n $LC 8090 || { stop_all; exit 1; }
  for a in 1 2 3; do
    ensure "$LONGP" $n $LC
    (cd isoflaw && $PY -u bench_extend.py --subject $S --workers $((NS * n)) >> $L 2>&1)
    e=$(cut)
    say "redraw pass $a left ${e:-?}"
    [ "$e" = "0" ] && break
  done
  stop_all
fi
say "MODEL_DONE missing ${m:-?}, cut-off answers left ${e:-?}, rows $(wc -l < isoflaw/bench/results-$S.jsonl)"
[ "$m" = "0" ]
