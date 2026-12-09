#!/bin/sh
# Runs once inside the cluster's runner pod (isoflaw/runner-essence), detached, when Gemma 4 12B moves to the rented
# card. It takes the model out of the cluster's redraw list, so the runner does not start its long-context server,
# then ends the model's main-run passes: bench/cluster_run.py gives up on a model after six passes that end without
# finishing, scales its servers to zero and hands the freed GPUs to the models with the most time left. The other
# models' runs are not touched. Log: logs/handoff-gemma.log.
cd /models/essence || exit 1
python - <<'PY'
import json, os
p = "bench/local-extend.json"
d = json.load(open(p))
if "gemma-4-12b-it" in d:
    if not os.path.exists(p + ".bak-20261206"):
        open(p + ".bak-20261206", "w").write(open(p).read())
    d.pop("gemma-4-12b-it")
    open(p + ".tmp", "w").write(json.dumps(d, indent=1))
    os.replace(p + ".tmp", p)
print("redraw list now:", sorted(d), flush=True)
PY
pat="bench_run.py --subjects gemma-4-12b""-it --out"
n=0
t=0
until grep -q "gemma-4-12b""-it server scaled to zero" logs/runner.log; do
  for p in /proc/[0-9]*; do
    [ "${p#/proc/}" = "$$" ] && continue
    c=$(tr "\0" " " < $p/cmdline 2>/dev/null)
    case "$c" in
      *"$pat"*) kill "${p#/proc/}" && n=$((n + 1)) && echo "$(date +%T) ended pass $n (pid ${p#/proc/})";;
    esac
  done
  sleep 10
  t=$((t + 10))
  [ $t -gt 1500 ] && { echo "$(date +%T) gave up after 25 minutes"; exit 1; }
done
echo "$(date +%T) HANDOFF_DONE rows: $(wc -l < bench/results-gemma-4-12b-it.jsonl)"
