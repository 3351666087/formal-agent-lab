#!/bin/sh
# On the home router: every 30 minutes pull the cluster's results, then score what is new (V parsing, code execution
# in a container with no network, the DeepSeek judge, the GLM-5 judge on a 20% sample) and rebuild the tables. Resumable; stop with: kill $(cat /srv/isoflaw/logs/score.pid)
R=/srv/isoflaw; K=$R/bin/kubectl
export KUBECONFIG=$R/secrets/kubeconfig
echo $$ > $R/logs/score.pid
while true; do
  echo "== $(date +%F' '%T)"
  $K -n isoflaw exec weights-recv -- sh -c 'cd /models/code/bench && tar -czf - results-*.jsonl 2>/dev/null' | tar -xzf - -C $R/bench/ 2>/dev/null
  # Gemini batch jobs (collect, cancel, resubmit) are run by bench/router_batch_cycle.sh since 2026-12-03
  docker run --rm -v $R:/w -w /w -e ISOFLAW_ENV=/w/secrets/env isoflaw:latest python bench_score.py --v
  docker run --rm --network none --memory 2g --cpus 2 -v $R:/w -w /w isoflaw:latest python bench_score.py --exec
  docker run --rm -v $R:/w -w /w -e ISOFLAW_ENV=/w/secrets/env isoflaw:latest python bench_score.py --judge deepseek-chat --workers 24
  # second judge on a fixed 20% sample of answers (bench_score.SECOND_JUDGE; user's choice on 2026-12-02, Bailian balance)
  docker run --rm -v $R:/w -w /w -e ISOFLAW_ENV=/w/secrets/env isoflaw:latest python bench_score.py --judge glm-5 --workers 24
  docker run --rm -v $R:/w -w /w isoflaw:latest python bench_analyze.py > /dev/null && echo "tables rebuilt"
  # when every small-model server in isoflaw has been scaled to zero (all runs done), hand the 4 GPUs back:
  # give back llm/llama-qwen38-27b and reopen llm/qwen38-vllm (both stopped on 2026-12-02 with the user's approval), once only
  if [ ! -f $R/logs/reopened-qwen38-vllm ]; then
    LEFT=$($K -n isoflaw get deploy -o jsonpath='{range .items[*]}{.spec.replicas}{"\n"}{end}' 2>/dev/null | awk '{s+=$1} END {print s+0}')
    N=$($K -n isoflaw get deploy -o name 2>/dev/null | wc -l)
    if [ "$N" -gt 0 ] && [ "$LEFT" = "0" ]; then
      $K -n llm scale deploy/llama-qwen38-27b --replicas=2 && echo "restored llm/llama-qwen38-27b (2 replicas, lent to isoflaw on 2026-12-02)"
      $K -n llm scale deploy/qwen38-vllm --replicas=1 && date > $R/logs/reopened-qwen38-vllm && echo "reopened llm/qwen38-vllm"
    fi
  fi
  sleep 1800
done
