#!/bin/sh
# serve.sh <model> <port> <slots> <tokens of context per slot> <chat flags...>
# One llama.cpp server for a small model, with the cluster's flags (bench/k8s/local.yaml and local-long.yaml) as on the
# rented card of 2026-12-07 (bench/autodl/supp_serve.sh): same build, same weights file, same tokens of context per
# slot. Only the number of slots differs. Its process id goes to logs/server-<port>.pid.
R=${ISO_ROOT:-/content/iso}
S=$1; P=$2; N=$3; C=$4; shift 4
export LD_LIBRARY_PATH=$R/llama.cpp/build/bin:/usr/local/cuda/lib64:$LD_LIBRARY_PATH
[ -e $R/mps/pipe/control ] && [ ! -f $R/logs/NO_MPS ] && export CUDA_MPS_PIPE_DIRECTORY=$R/mps/pipe CUDA_MPS_LOG_DIRECTORY=$R/mps/log
echo $$ > $R/logs/server-$P.pid
exec $R/llama.cpp/build/bin/llama-server --host 127.0.0.1 --port "$P" -m $R/weights/$S.gguf --alias "$S" -ngl 99 \
  -c $((N * C)) -np "$N" "$@" --flash-attn on --cache-type-k q8_0 --cache-type-v q8_0 -t 4 --metrics
