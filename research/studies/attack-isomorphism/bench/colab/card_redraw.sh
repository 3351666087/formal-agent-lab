#!/bin/sh
# card_redraw.sh <model>...: on a rented card, redraw the cut-off answers of the named models one after another
# (run_model.sh with ISO_REDRAW_ONLY=1). A model starts once its weights are checked (weights/<model>.ok) and its
# main-run file, drawn on another machine, has been copied here (isoflaw/bench/results-<model>.ready marks the copy
# as complete). Lists and flags: models-big.txt. Log: logs/run-all.log; the end is logs/ALL_DONE.
R=${ISO_ROOT:-/root/iso}
cd $R || exit 1
mkdir -p logs mps/pipe mps/log
L=$R/logs/run-all.log
say() { echo "$(date +%T) $*" >> $L; }
if ! pgrep -f "nvidia-cuda-mps-control -d" > /dev/null; then
  CUDA_MPS_PIPE_DIRECTORY=$R/mps/pipe CUDA_MPS_LOG_DIRECTORY=$R/mps/log nvidia-cuda-mps-control -d >> $L 2>&1
  sleep 3
fi
say "start (redraw only: $*): $(nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader | head -1)"
for S in "$@"; do
  [ -f logs/DONE-$S ] && continue
  until [ -f weights/$S.ok ] && [ -f isoflaw/bench/results-$S.ready ]; do sleep 5; done
  line=$(grep "^$S " models-big.txt)
  say "$S: weights checked, main-run file here; redraw starting"
  ISO_REDRAW_ONLY=1 sh run_model.sh $line < /dev/null
  rc=$?
  say "$S: ended rc=$rc"
  [ $rc = 0 ] && touch logs/DONE-$S
done
{ date; cat $L; wc -l isoflaw/bench/results-*.jsonl isoflaw/bench/extend-log.jsonl; } > logs/ALL_DONE 2>&1
