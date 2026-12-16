#!/bin/sh
# Keeps the servers of the current layout alive until the redraw is over. logs/layout lists them, one per line:
# "<port> <slots> <tokens of context per slot>". A server whose process is gone is started again (its requests in
# flight fail and the runners send them again); the MPS daemon is started again first if it is gone. Does nothing
# while logs/EXTEND_HOLD exists (phase2.sh is rearranging the servers).
R=/root/autodl-tmp
cd $R || exit 1
while [ ! -f logs/EXTEND_DONE ]; do
  sleep 60
  [ -f logs/EXTEND_DONE ] && break
  [ -f logs/EXTEND_HOLD ] && continue
  if ! pgrep -f "nvidia-cuda-mps-control -d" > /dev/null; then
    echo "$(date +%T) MPS daemon gone; starting it" >> logs/watchdog.log
    CUDA_MPS_PIPE_DIRECTORY=$R/mps/pipe CUDA_MPS_LOG_DIRECTORY=$R/mps/log nvidia-cuda-mps-control -d
    sleep 3
  fi
  while read -r port slots ctx; do
    pid=$(cat logs/server-$port.pid 2>/dev/null)
    if [ -z "$pid" ] || ! kill -0 "$pid" 2>/dev/null; then
      echo "$(date +%T) server $port gone; starting it again" >> logs/watchdog.log
      setsid nohup sh isoflaw/autodl/serve.sh "$port" "$slots" "$ctx" >> logs/server-$port.log 2>&1 < /dev/null &
    fi
  done < logs/layout
done
