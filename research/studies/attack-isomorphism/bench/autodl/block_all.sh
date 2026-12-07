#!/bin/sh
# block_all.sh: on the first rented card, once its own run (Gemma 4 12B's supplement, logs/ALL_DONE) is over, redraw
# the cut-off block answers of Granite 4.2 8B that the school cluster hands over, taken from the end of the cluster's
# queue (redraw_block.sh, in $R/isoflaw-block; a list, so that another model can follow). A model starts only if its
# weights file has the checksum of the cluster's file. Log: logs/block-all.log; the end is logs/BLOCK_ALL_DONE.
R=/root/autodl-tmp
cd $R || exit 1
L=$R/logs/block-all.log
say() { echo "$(date +%T) $*" >> $L; }
while [ ! -f logs/ALL_DONE ]; do sleep 20; done
t=0
while pgrep -x llama-server > /dev/null; do
  sleep 5
  t=$((t + 5))
  [ $t -gt 300 ] && { say "the card's own servers are still up five minutes after its run ended; not started"; exit 1; }
done
if ! pgrep -f "nvidia-cuda-mps-control -d" > /dev/null; then
  CUDA_MPS_PIPE_DIRECTORY=$R/mps/pipe CUDA_MPS_LOG_DIRECTORY=$R/mps/log nvidia-cuda-mps-control -d
  sleep 3
fi
while read -r S LC FLAGS; do
  t=0   # a weights file that is still being fetched: wait for it, forty minutes at most
  while { [ ! -f weights/$S.gguf ] || [ -e weights/$S.gguf.aria2 ]; } && [ $t -lt 2400 ]; do sleep 10; t=$((t + 10)); done
  if ! (cd weights && grep " $S.gguf\$" SHA256SUMS | sha256sum -c - > /dev/null 2>&1); then
    say "$S: the weights file is missing or its checksum is not the cluster's; model skipped"
    continue
  fi
  say "$S: weights checked; starting"
  sh isoflaw/autodl/redraw_block.sh $S $LC $FLAGS < /dev/null
  say "$S: ended rc=$?"
done <<'LIST'
granite-4.2-8b 32768 --jinja
LIST
touch logs/BLOCK_ALL_DONE
