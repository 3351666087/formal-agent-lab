#!/bin/sh
# On the home router: download the small models' GGUF files, then push each to the school cluster's model volume
# (pod isoflaw/weights-recv, /models). Resumable; progress in /srv/isoflaw/logs/weights.log.
set -u
R=/srv/isoflaw; W=$R/weights; K=$R/bin/kubectl
mkdir -p "$W" "$R/bin" "$R/logs"
export KUBECONFIG=$R/secrets/kubeconfig
[ -x "$K" ] || { curl -sL --retry 5 -o "$K" https://dl.k8s.io/release/v1.36.2/bin/linux/amd64/kubectl && chmod +x "$K"; }
python3 -c "
import json; d = json.load(open('$R/bench/local-weights.json'))
[print(k, v['repo'], v['file']) for k, v in d.items()]" > "$W/list.txt"
push() {  # name file
  remote=$("$K" -n isoflaw exec weights-recv -- stat -c %s "/models/$1.gguf" 2>/dev/null || echo 0)
  local_size=$(stat -c %s "$W/$2")
  if [ "$remote" = "$local_size" ]; then echo "$(date +%T) already on cluster: $1"; return 0; fi
  t0=$(date +%s)
  "$K" -n isoflaw cp "$W/$2" "weights-recv:/models/$1.gguf.part" && \
    "$K" -n isoflaw exec weights-recv -- mv "/models/$1.gguf.part" "/models/$1.gguf" && \
    echo "$(date +%T) pushed $1 ($local_size bytes) in $(( $(date +%s) - t0 ))s"
}
PUSHPID=""
while read -r name repo file; do
  until curl -sfL -C - --retry 5 -o "$W/$file" "https://huggingface.co/$repo/resolve/main/$file"; do
    echo "$(date +%T) retry download $file"; sleep 15; done
  echo "$(date +%T) downloaded $file $(du -h "$W/$file" | cut -f1)"
  [ -n "$PUSHPID" ] && wait "$PUSHPID"
  push "$name" "$file" &
  PUSHPID=$!
done < "$W/list.txt"
wait
echo "$(date +%T) ALL DONE"
"$K" -n isoflaw exec weights-recv -- ls -la /models
