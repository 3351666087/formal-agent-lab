#!/bin/sh
# Copy the essence block's result files from the home router and the school cluster into bench/essence/data/
# (one file per source; bench_essence_analyze.py reads every *.jsonl there). Run from anywhere; safe to repeat.
#   sh bench/essence/fetch_results.sh            both
#   sh bench/essence/fetch_results.sh router     only the router's files (API models)
#   sh bench/essence/fetch_results.sh cluster    only the school cluster's files
# Needs bench/sshproxy/ssh_config (router) and ~/.kube/fal-vuln-lab-tunnel.yaml (cluster). The cluster's tunnel drops
# long streams now and then, so each file is tried up to six times and replaced only by a complete copy.
cd "$(dirname "$0")/../.." || exit 1
D=bench/essence/data
mkdir -p $D
export KUBECONFIG=~/.kube/fal-vuln-lab-tunnel.yaml
get() {  # get <target file> <command that writes the gzipped file to stdout>
  out=$1; shift
  for try in 1 2 3 4 5 6; do
    if "$@" 2>/dev/null | gunzip > $D/.tmp 2>/dev/null && [ -s $D/.tmp ]; then mv $D/.tmp "$out"; return 0; fi
    sleep 3
  done
  echo "FAILED $out"
}
if [ "${1:-router}" = router ]; then
  for f in results results-gemini results-qwen4-max results-qwen-open results-r1-1.5b; do
    get $D/router-$f.jsonl ssh -F bench/sshproxy/ssh_config docker-final "gzip -c /srv/isoflaw/bench/essence/$f.jsonl"
  done
fi
if [ "${1:-cluster}" = cluster ]; then
  for m in gemma-4-12b-it gemma-4-e4b-it granite-4.2-8b llama-3.1-8b ministral-3-8b olmo-3-7b phi-4 r1-distill-qwen-7b; do
    get $D/cluster-$m.jsonl kubectl -n isoflaw exec weights-recv -- gzip -c /models/essence/bench/results-$m.jsonl
  done
fi
rm -f $D/.tmp
wc -l $D/*.jsonl
