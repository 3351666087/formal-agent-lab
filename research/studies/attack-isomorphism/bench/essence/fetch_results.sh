#!/bin/sh
# Copy the essence block's result files from the home router and the school cluster into bench/essence/data/
# (one file per source; bench_essence_analyze.py reads every *.jsonl there). Run from anywhere; safe to repeat.
#   sh bench/essence/fetch_results.sh            both
#   sh bench/essence/fetch_results.sh router     only the router's files (API models)
#   sh bench/essence/fetch_results.sh cluster    only the school cluster's files
# Needs bench/sshproxy/ssh_config (router) and ~/.kube/fal-vuln-lab-tunnel.yaml (cluster).
# On the cluster's link, "kubectl exec" loses the last bytes of its output when the remote command exits as soon as
# it has written them (measured 2026-12-06: 11 of 12 streams of 3 MB short by 6 to 55 KB; none short when the command
# stayed alive one second longer; with SPDY the loss is silent). kpull therefore keeps the remote command waiting
# until every byte is here. A file is replaced only by a copy that gunzip accepts, and tried up to six times.
cd "$(dirname "$0")/../.." || exit 1
D=bench/essence/data
mkdir -p $D
export KUBECONFIG=~/.kube/fal-vuln-lab-tunnel.yaml
get() {  # get <target file> <command that writes the gzipped file to stdout>
  out=$1; shift
  for try in 1 2 3 4 5 6; do
    if "$@" 2>/dev/null | gunzip > $D/.tmp 2>/dev/null && [ -s $D/.tmp ]; then mv $D/.tmp "$out"; return 0; fi
    echo "incomplete copy of $out (try $try)" >&2
    sleep 3
  done
  echo "FAILED $out"
}
kpull() {  # kpull <file on the cluster>: that file, gzipped, on stdout
  # The remote side says how many bytes follow, sends them, then waits for a line on its standard input.
  # That line is sent only after all the bytes have arrived, so the stream never ends while data is on the way.
  rm -f $D/.ack; mkfifo $D/.ack; exec 3<>$D/.ack
  kubectl -n isoflaw exec -i weights-recv -- sh -c \
    't=/tmp/pull-$$.gz; gzip -c "$1" > $t 2>/dev/null; wc -c < $t; cat $t; rm -f $t; read x' sh "$1" <&3 |
    { read n; [ -n "$n" ] && head -c "$n"; echo >&3; cat > /dev/null; }
}
if [ "${1:-router}" = router ]; then
  for f in results results-gemini results-qwen4-max results-qwen-open results-r1-1.5b; do
    get $D/router-$f.jsonl ssh -F bench/sshproxy/ssh_config docker-final "gzip -c /srv/isoflaw/bench/essence/$f.jsonl"
  done
fi
if [ "${1:-cluster}" = cluster ]; then
  for m in gemma-4-e4b-it granite-4.2-8b llama-3.1-8b ministral-3-8b olmo-3-7b phi-4 r1-distill-qwen-7b; do
    get $D/cluster-$m.jsonl kpull /models/essence/bench/results-$m.jsonl
  done
  # Gemma 4 12B moved to a rented GPU on 2026-12-06 (bench/analysis-plan.md, Clarification E). Its file is read from
  # that machine while it can be reached. The cluster's copy stops at the hand-off (988 rows) until the finished file
  # is copied back to it, so a copy "from the cluster" is complete only after that.
  A="ssh -F bench/sshproxy/ssh_config -o BatchMode=yes -o ConnectTimeout=10 autodl"
  if $A true 2>/dev/null; then
    get $D/cluster-gemma-4-12b-it.jsonl $A "gzip -c /root/autodl-tmp/isoflaw/bench/results-gemma-4-12b-it.jsonl"
    echo "gemma-4-12b-it: from the rented GPU"
  else
    get $D/cluster-gemma-4-12b-it.jsonl kpull /models/essence/bench/results-gemma-4-12b-it.jsonl
    echo "gemma-4-12b-it: from the cluster"
  fi
fi
rm -f $D/.tmp $D/.ack
wc -l $D/*.jsonl
