#!/bin/sh
# phi4_nofusion.sh: Phi-4's supplement on this card with CUDA operator fusion off (GGML_CUDA_DISABLE_FUSION=1), the
# setting with which llama-server loads Phi-4 here (bench/analysis-plan.md, note to Amendment H of 2026-12-07 17:00).
# Everything else is supp_model.sh as for the other models. Log: logs/phi4-nofusion.log; the end is
# logs/PHI4_NOFUSION_DONE, which holds the return code.
R=/root/autodl-tmp
cd $R || exit 1
L=$R/logs/phi4-nofusion.log
export GGML_CUDA_DISABLE_FUSION=1
echo "$(date +%T) phi-4 with GGML_CUDA_DISABLE_FUSION=1: starting" >> $L
sh isoflaw/autodl/supp_model.sh phi-4 8192 16384 --jinja < /dev/null
rc=$?
echo "$(date +%T) phi-4: rc=$rc" >> $L
[ $rc -eq 0 ] && touch logs/DONE-phi-4
echo $rc > logs/PHI4_NOFUSION_DONE
