#!/bin/sh
# supp_serve.sh <model> <port> <slots> <tokens of context per slot> <chat flags...>
# One llama.cpp server for a small model on the second rented card, with the cluster's flags (bench/k8s/local.yaml and
# local-long.yaml): same build, same weights file, same tokens of context per slot. Only the number of slots differs.
# Its process id goes to logs/server-<port>.pid.
R=/root/autodl-tmp
S=$1; P=$2; N=$3; C=$4; shift 4
export LD_LIBRARY_PATH=$R/llama.cpp/build/bin:/usr/local/cuda/lib64:$LD_LIBRARY_PATH
# with the MPS daemon running, several servers' kernels run side by side on the one card (see serve.sh)
[ -e $R/mps/pipe/control ] && export CUDA_MPS_PIPE_DIRECTORY=$R/mps/pipe CUDA_MPS_LOG_DIRECTORY=$R/mps/log
echo $$ > $R/logs/server-$P.pid
exec $R/llama.cpp/build/bin/llama-server --host 127.0.0.1 --port "$P" -m $R/weights/$S.gguf --alias "$S" -ngl 99 \
  -c $((N * C)) -np "$N" "$@" --flash-attn on --cache-type-k q8_0 --cache-type-v q8_0 -t 4 --metrics
