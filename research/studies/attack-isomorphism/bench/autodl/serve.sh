#!/bin/sh
# serve.sh <port> <slots> <tokens of context per slot>
# One llama.cpp server for Gemma 4 12B on the rented card, with the cluster's flags (bench/router_weights.sh and the
# cluster's Deployments): same build, same weights file, same per-slot context (8,192 for the main run, 34,816 for the
# redraw of cut-off answers). Only the number of slots differs. Its process id goes to logs/server-<port>.pid.
R=/root/autodl-tmp
export LD_LIBRARY_PATH=$R/llama.cpp/build/bin:/usr/local/cuda/lib64:$LD_LIBRARY_PATH
# Without NVIDIA MPS the card serves one process at a time and two servers together were no faster than one
# (measured 2026-12-06: 956 tokens/s against 1,052). With the MPS daemon running, their kernels run side by side.
[ -e $R/mps/pipe/control ] && export CUDA_MPS_PIPE_DIRECTORY=$R/mps/pipe CUDA_MPS_LOG_DIRECTORY=$R/mps/log
echo $$ > $R/logs/server-$1.pid
exec $R/llama.cpp/build/bin/llama-server --host 127.0.0.1 --port "$1" -m $R/weights/gemma-4-12b-it.gguf \
  --alias gemma-4-12b-it -ngl 99 -c $(($2 * $3)) -np "$2" --jinja --flash-attn on --cache-type-k q8_0 --cache-type-v q8_0 \
  -t 4 --metrics
