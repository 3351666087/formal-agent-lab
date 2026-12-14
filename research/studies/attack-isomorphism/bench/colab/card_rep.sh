#!/bin/sh
# card_rep.sh <model> <n>: on a rented card, draw answer round n of one model (main run and redraw of that round's
# cut-off answers; run_model.sh with ISO_REP=n). Starts once the weights are checked (weights/<model>.ok) and no other
# run_model.sh is running on the card. Flags: the model's line in models-big.txt. Log: logs/run-all.log; the end is
# logs/ALL_DONE.
R=${ISO_ROOT:-/root/iso}
S=$1; N=$2
cd $R || exit 1
mkdir -p logs mps/pipe mps/log
L=$R/logs/run-all.log
say() { echo "$(date +%T) $*" >> $L; }
until [ -f weights/$S.ok ]; do sleep 5; done
while pgrep -f "sh run_model.sh" > /dev/null; do sleep 10; done
if ! pgrep -f "nvidia-cuda-mps-control -d" > /dev/null; then
  CUDA_MPS_PIPE_DIRECTORY=$R/mps/pipe CUDA_MPS_LOG_DIRECTORY=$R/mps/log nvidia-cuda-mps-control -d >> $L 2>&1
  sleep 3
fi
line=$(grep "^$S " models-big.txt)
say "$S: answer round $N only; starting ($(nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader | head -1))"
ISO_REP=$N sh run_model.sh $line < /dev/null
rc=$?
say "$S round $N: ended rc=$rc"
[ $rc = 0 ] && touch logs/DONE-$S-rep$N
{ date; cat $L; wc -l isoflaw/bench/results-*.jsonl isoflaw/bench/extend-log.jsonl; } > logs/ALL_DONE 2>&1
