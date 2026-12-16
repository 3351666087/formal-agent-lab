#!/bin/sh
# On the home router: make llm/qwen38-vllm start without any network access.
# 1 download Qwen/Qwen3.8-27B (55.6 GB) and the three pip packages; 2 push both to its volume (vllm-models) through
# a temporary pod; 3 patch the deployment to install offline, serve the local copy and use the vLLM image already on
# iot-w04. Replicas stay as they are (0). Resumable; log in /srv/isoflaw/logs/vllm-prep.log.
set -u
R=/srv/isoflaw; V=$R/vllm; K=$R/bin/kubectl
export KUBECONFIG=$R/secrets/kubeconfig
mkdir -p $V/Qwen3.8-27B $V/wheels
log() { echo "$(date +%F' '%T) $*"; }
# packages for the vLLM image. Correction 2026-12-03: the image runs Python 3.14.10 (vllm 0.34.0rc1, torch 2.14.0,
# transformers 5.23.0 already installed), not 3.12; only the bitsandbytes and vllm-bnb-plugin wheels are used, installed
# with --no-deps (bench/vllm/qwen38-vllm-patch.json). Both are pure-Python wheels, so the 3.12 download works.
docker run --rm -v $V/wheels:/w python:3.12-slim sh -c 'pip download -q -d /w "transformers>=5.8.0" && pip download -q -d /w --no-deps "bitsandbytes>=0.46.1" "vllm-bnb-plugin==0.0.3"' && log "wheels: $(ls $V/wheels | wc -l) files"
# model files
python3 -c "
import json, urllib.request
t = json.load(urllib.request.urlopen('https://huggingface.co/api/models/Qwen/Qwen3.8-27B/tree/main', timeout=120))
[print(f['path'], f.get('size', 0)) for f in t if f.get('type') == 'file']" > $V/files.txt
while read -r f size; do
  until [ -f "$V/Qwen3.8-27B/$f" ] && [ "$(stat -c %s "$V/Qwen3.8-27B/$f")" = "$size" ]; do
    curl -sfL -C - --retry 5 -o "$V/Qwen3.8-27B/$f" "https://huggingface.co/Qwen/Qwen3.8-27B/resolve/main/$f" || sleep 15
  done
done < $V/files.txt
log "model downloaded: $(du -sh $V/Qwen3.8-27B | cut -f1)"
# push
$K apply -f $R/bench/vllm/recv.yaml >/dev/null 2>&1
$K -n llm wait --for=condition=Ready pod/vllm-recv --timeout=3600s >/dev/null
$K -n llm exec vllm-recv -- mkdir -p /models/wheels /models/Qwen3.8-27B
(cd $V/wheels && tar -cf - .) | $K -n llm exec -i vllm-recv -- tar -xf - -C /models/wheels && log "wheels pushed"
while read -r f size; do
  until [ "$($K -n llm exec vllm-recv -- stat -c %s "/models/Qwen3.8-27B/$f" 2>/dev/null)" = "$size" ]; do
    $K -n llm cp "$V/Qwen3.8-27B/$f" "vllm-recv:/models/Qwen3.8-27B/$f" || sleep 15
  done
  log "pushed $f"
done < $V/files.txt
log "model pushed: $($K -n llm exec vllm-recv -- du -sh /models/Qwen3.8-27B | cut -f1)"
# patch the deployment (replicas unchanged)
$K -n llm patch deploy qwen38-vllm --type strategic --patch-file $R/bench/vllm/qwen38-vllm-patch.json && log "deployment patched"
$K -n llm delete pod vllm-recv --wait=false >/dev/null 2>&1
log "DONE"
