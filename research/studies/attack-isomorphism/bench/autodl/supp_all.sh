#!/bin/sh
# supp_all.sh: the BS supplement's answers (bench/analysis-plan.md, Amendment 2026-12-07 H) of the seven small models
# whose block answers were drawn on the school cluster, on the second rented card, one model after another
# (supp_model.sh). A model starts once its weights file is complete and has the checksum of the cluster's file
# (weights/SHA256SUMS). Lines of the list: <model> <tokens per slot, main run> <tokens per slot, redraw> <chat flags>,
# all from the cluster's Deployments (bench/k8s/local.yaml, local-long.yaml). Log: logs/supp-all.log; logs/DONE-<model>
# marks a finished model, and the end is logs/ALL_DONE.
R=/root/autodl-tmp
cd $R || exit 1
L=$R/logs/supp-all.log
say() { echo "$(date +%T) $*" >> $L; }
if ! pgrep -f "nvidia-cuda-mps-control -d" > /dev/null; then
  CUDA_MPS_PIPE_DIRECTORY=$R/mps/pipe CUDA_MPS_LOG_DIRECTORY=$R/mps/log nvidia-cuda-mps-control -d
  sleep 3
fi
while read -r S MC LC FLAGS; do
  [ -f logs/DONE-$S ] && continue
  size=$(sed -n "s/^$S [^ ]* [^ ]* [^ ]* //p" weights/list.txt)
  until [ "$(stat -L -c %s weights/$S.gguf 2>/dev/null)" = "$size" ] && [ ! -e "$(readlink -f weights/$S.gguf).aria2" ]; do
    sleep 20
  done
  if ! (cd weights && grep " $S.gguf\$" SHA256SUMS | sha256sum -c - > /dev/null 2>&1); then
    say "$S: the weights file's checksum is not the cluster's; model skipped"
    continue
  fi
  say "$S: weights checked; starting"
  sh isoflaw/autodl/supp_model.sh $S $MC $LC $FLAGS < /dev/null
  rc=$?
  say "$S: ended rc=$rc"
  [ $rc = 0 ] && touch logs/DONE-$S
done <<'LIST'
llama-3.1-8b 8192 32768 --jinja
gemma-4-e4b-it 8192 32768 --jinja
ministral-3-8b 8192 32768 --jinja
olmo-3-7b 6144 24576 --chat-template chatml
r1-distill-qwen-7b 16384 32768 --jinja
phi-4 8192 16384 --jinja
granite-4.2-8b 8192 32768 --jinja
LIST
{
  date
  cat $L
  wc -l isoflaw/bench/results-*.jsonl isoflaw/bench/extend-log.jsonl
} > logs/ALL_DONE 2>&1
