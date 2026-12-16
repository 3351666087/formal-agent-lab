#!/bin/sh
# On the home router (2026-12-03, user: "Test the GPTQ build"): download the community GPTQ build of Qwen3.8-27B for
# llm/qwen38-vllm (bitsandbytes in-flight quantization cannot load this model in its vLLM) and push it to that
# deployment's volume through the test pod llm/vllm-gptq-test. hf-mirror.com only redirects to huggingface.co, which
# the cluster cannot reach. Resumable; the shards are pushed in parallel. Log: logs/gptq-fetch.log.
set -u
REPO=SergiioB/Qwen3.8-27B-GPTQ-Int4-sym-G128-MTP-BF16
R=/srv/isoflaw; V=$R/vllm/Qwen3.8-27B-GPTQ-Int4; K=$R/bin/kubectl; DST=/models/Qwen3.8-27B-GPTQ-Int4
export KUBECONFIG=$R/secrets/kubeconfig
log() { echo "$(date +%F' '%T) $*"; }
mkdir -p $V
python3 -c "
import json, urllib.request
t = json.load(urllib.request.urlopen('https://huggingface.co/api/models/$REPO/tree/main', timeout=120))
[print(f['path'], f.get('size', 0)) for f in t if f.get('type') == 'file']" > $V.files || { log "file list failed"; exit 1; }
log "$(wc -l < $V.files) files, $(awk '{s+=$2} END {printf "%.1f", s/1e9}' $V.files) GB"
fetch() {  # one file, resumed with -C -; the files download in parallel (one stream slowed to ~2 MB/s on 12-03)
  f=$1; size=$2
  until [ -f "$V/$f" ] && [ "$(stat -c %s "$V/$f")" = "$size" ]; do
    curl -sfL -C - --retry 5 -o "$V/$f" "https://huggingface.co/$REPO/resolve/main/$f" || sleep 15
  done
}
while read -r f size; do fetch "$f" "$size" & done < $V.files
wait
log "downloaded: $(du -sh $V | cut -f1)"
$K -n llm exec vllm-gptq-test -- mkdir -p $DST
push() {
  f=$1; size=$2
  until [ "$($K -n llm exec vllm-gptq-test -- stat -c %s "$DST/$f" 2>/dev/null)" = "$size" ]; do
    $K -n llm cp "$V/$f" "vllm-gptq-test:$DST/$f" >/dev/null 2>&1 || sleep 15
  done
  log "pushed $f"
}
while read -r f size; do push "$f" "$size" & done < $V.files
wait
log "pushed all: $($K -n llm exec vllm-gptq-test -- du -sh $DST | cut -f1)"
log DONE
