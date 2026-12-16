#!/bin/sh
# extend_loop.sh [process id of a redraw pass that is already running]
# Redraws Gemma 4 12B's cut-off answers in passes (bench_extend.py unchanged) while the main run goes on, then at most
# three more passes once the main run is over, as bench/cluster_run.py does. Each pass reads its worker count from
# logs/extend-workers. A pass stopped on purpose (logs/EXTEND_RESTART) is not counted, and no pass starts while
# logs/EXTEND_HOLD exists.
R=/root/autodl-tmp
cd $R/isoflaw || exit 1
export ISOFLAW_BLOCK=essence
PY=/root/miniconda3/bin/python
L=$R/logs/extend-gemma.log
S=gemma-4-12b-it
[ -n "$1" ] && while kill -0 "$1" 2>/dev/null; do sleep 30; done
after=0
while [ $after -lt 3 ]; do
  while [ -f $R/logs/EXTEND_HOLD ]; do sleep 5; done   # the servers are being rearranged
  over=0
  [ -f $R/logs/MAIN_DONE ] && over=1
  n=$($PY bench_extend.py --subject $S --dry | sed -n 's/^to extend: //p')
  echo "$(date +%T) to extend ${n:-?}; main run over: $over" >> $L
  if [ "${n:-0}" -gt 0 ]; then
    $PY -u bench_extend.py --subject $S --workers "$(cat $R/logs/extend-workers)" >> $L 2>&1 &
    echo $! > $R/logs/extend.pid
    wait $!
    if [ -f $R/logs/EXTEND_RESTART ]; then
      rm -f $R/logs/EXTEND_RESTART
      continue
    fi
    [ $over = 1 ] && after=$((after + 1))
  elif [ $over = 1 ]; then
    break
  else
    sleep 120
  fi
done
echo "$(date +%T) EXTEND_DONE" >> $L
touch $R/logs/EXTEND_DONE
