#!/bin/sh
# Copy the IsoFlaw runner to the home router's Docker VM (/srv/isoflaw) and set up its Python environment.
# Secrets: only the keys the runner needs are copied, into /srv/isoflaw/secrets (mode 600); nothing is printed.
#   sh bench_deploy.sh            # code, items and secrets
#   sh bench_deploy.sh code       # code and items only
set -eu
HERE=$(cd "$(dirname "$0")" && pwd)
REPO=$(cd "$HERE/../../.." && pwd)
SSHCFG=${SSHCFG:-$HOME/Code/home-router/tools/ssh_config}  # from the sandbox: SSHCFG=bench/sshproxy/ssh_config
H=docker-final
R=/srv/isoflaw
ssh -F "$SSHCFG" $H "mkdir -p $R/bench/items $R/secrets $R/logs && chmod 700 $R/secrets"
cd "$HERE"
FILES="bench_env.py bench_batch.py bench_items.py bench_run.py bench_score.py bench_analyze.py bench_paper.py bench_think.py bench_annotate.py round2_items.py models.py probe_prompts.py bench/items bench/SPEC.md bench/annotation/GUIDE.md"
[ -f bench_local.py ] && FILES="$FILES bench_local.py"
[ -f bench/local-models.json ] && FILES="$FILES bench/local-models.json"
FILES="$FILES bench/local-weights.json bench/router_weights.sh bench/router_run.sh bench/router_status.sh bench/router_score.sh bench/debug_peek.py bench/router_start_scoring.sh bench/router_gemini_aistudio.sh bench/router_gemini_batch.sh bench/router_neon_batch.sh bench/router_restart_loop.sh bench/router_vllm_prep.sh bench/vllm bench/purge_scores.py bench/router_purge_granite.sh bench/cluster_run.py bench_extend.py bench/local-extend.json bench/renumber_reruns.py bench/router_neon_to_us.sh bench/neon-us-job.json bench/router_split_us_eu.sh bench/router_resplit.sh bench/router_harvest_test.sh bench/router_batch_cycle.sh bench/router_gptq_fetch.sh bench/router_gemini_online.sh bench_gemini_online.py bench_gemini_priority_probe.py bench_gemini_deferred.py bench/router_deferred_probe.sh bench/router_deferred.sh bench/router_deferred2.sh bench/router_batch2.sh bench_harvest.py bench/router_harvest2.sh bench_gemini_flex_probe.py bench_gemini_aistudio_batch.py bench/router_online_probe.sh bench/router_online2.sh bench/router_aistudio_all.sh"
COPYFILE_DISABLE=1 tar -czf - $FILES | ssh -F "$SSHCFG" $H "tar -xzf - -C $R"
if [ "${1:-all}" != "code" ]; then
  T=$(mktemp)
  chmod 600 "$T"
  grep -E '^(GEMINI_API_KEY|GEMINI_API_KEY_TRIAL|BAILIAN_API_KEY|BAILIAN_BASE_URL|DEEPSEEK_API_KEY|DEEPSEEK_BASE_URL|VERTEX_TRIAL_PROJECT|VERTEX_TRIAL_LOCATION)=' "$REPO/.env" > "$T"
  scp -q -F "$SSHCFG" "$T" $H:$R/secrets/env
  rm -f "$T"
  scp -q -F "$SSHCFG" "$HOME/.config/gcloud-trial/application_default_credentials.json" $H:$R/secrets/adc-trial.json
  scp -q -F "$SSHCFG" "$HOME/.kube/fal-vuln-lab-tunnel.yaml" $H:$R/secrets/kubeconfig
  ssh -F "$SSHCFG" $H "chmod 600 $R/secrets/*"
fi
# the runner lives in a small Docker image (the VM's Python has no venv/pip)
ssh -F "$SSHCFG" $H "cd $R && printf 'FROM python:3.13-slim\nRUN pip install --no-cache-dir httpx\n' > Dockerfile && docker build -q -t isoflaw:latest . >/dev/null && docker run --rm -v $R:/w -w /w -e ISOFLAW_ENV=/w/secrets/env isoflaw:latest python bench_run.py --dry | tail -1"
