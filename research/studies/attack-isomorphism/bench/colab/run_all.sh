#!/bin/sh
# run_all.sh: the models of models.txt one after another (run_model.sh), each once its weights are checked and the
# build exists. Lines of models.txt: <model> <tokens per slot, main run> <tokens per slot, redraw> <servers>
# <most slots, main> <most slots, redraw> <chat flags>, the first three and the flags from the cluster's Deployments
# (bench/k8s/local.yaml, local-long.yaml). With more than one server the NVIDIA MPS daemon is tried, as on the rented
# card; if the first model's servers do not come up with it, it is switched off and the model starts again.
# Log: logs/run-all.log; logs/DONE-<model> marks a finished model, and the end is logs/ALL_DONE.
R=${ISO_ROOT:-/content/iso}
cd $R || exit 1
mkdir -p logs
L=$R/logs/run-all.log
say() { echo "$(date +%T) $*" >> $L; }
[ -f logs/ALL_DONE ] && exit 0
exec 9> logs/run-all.lock
flock -n 9 || exit 0
NS1=$(awk 'NR==1{print $4}' models.txt)
MPS=0
if [ "$NS1" -gt 1 ] && [ ! -f logs/NO_MPS ] && command -v nvidia-cuda-mps-control > /dev/null; then
  mkdir -p mps/pipe mps/log
  if ! pgrep -f "nvidia-cuda-mps-control -d" > /dev/null; then
    CUDA_MPS_PIPE_DIRECTORY=$R/mps/pipe CUDA_MPS_LOG_DIRECTORY=$R/mps/log nvidia-cuda-mps-control -d >> $L 2>&1
    sleep 3
  fi
  [ -e mps/pipe/control ] && MPS=1
fi
say "start: $(nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader | head -1); MPS daemon $MPS; $(nproc) cores"
mps_off() {
  echo quit | CUDA_MPS_PIPE_DIRECTORY=$R/mps/pipe CUDA_MPS_LOG_DIRECTORY=$R/mps/log nvidia-cuda-mps-control >> $L 2>&1
  touch logs/NO_MPS
  MPS=0
  sleep 5
}
while read -r S MC LC NS MAXM MAXL FLAGS; do
  [ -n "$S" ] || continue
  [ -f logs/DONE-$S ] && continue
  until [ -f weights/$S.ok ] || [ -f weights/$S.bad ]; do sleep 10; done
  [ -f weights/$S.bad ] && { say "$S: the weights file's checksum is not the cluster's; model skipped"; continue; }
  until [ -x llama.cpp/build/bin/llama-server ] || [ -f logs/BUILD_FAILED ]; do sleep 10; done
  [ -f logs/BUILD_FAILED ] && { say "no build; stopped"; exit 1; }
  say "$S: weights checked; starting"
  sh run_model.sh $S $MC $LC $NS $MAXM $MAXL $FLAGS < /dev/null
  rc=$?
  if [ $rc != 0 ] && [ $MPS = 1 ] && [ ! -s isoflaw/bench/results-$S.jsonl ]; then
    say "$S: no server came up with the MPS daemon; daemon off, model started again"
    mps_off
    sh run_model.sh $S $MC $LC $NS $MAXM $MAXL $FLAGS < /dev/null
    rc=$?
  fi
  say "$S: ended rc=$rc"
  [ $rc = 0 ] && touch logs/DONE-$S
done < models.txt
{
  date
  cat $L
  wc -l isoflaw/bench/results-*.jsonl isoflaw/bench/extend-log.jsonl
} > logs/ALL_DONE 2>&1
