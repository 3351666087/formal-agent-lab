#!/bin/sh
# run_main.sh <workers>
# Gemma 4 12B's missing main-run calls on the rented card: bench_run.py unchanged, token cap 6,144 as on the cluster,
# sent through lb.py to the short-context servers. Passes repeat until nothing is missing (at most six failed passes,
# as in bench/cluster_run.py). Writes logs/MAIN_DONE when it stops.
R=/root/autodl-tmp
cd $R/isoflaw || exit 1
export ISOFLAW_BLOCK=essence ISOFLAW_ENV=$R/isoflaw/no-secrets.env
PY=/root/miniconda3/bin/python
L=$R/logs/main-gemma.log
S=gemma-4-12b-it
missing() { $PY bench_run.py --dry --subjects $S --out bench/results-$S.jsonl | sed -n "s/.*'$S': \([0-9]*\).*/\1/p"; }
failed=0
while [ $failed -lt 6 ]; do
  $PY -u bench_run.py --subjects $S --out bench/results-$S.jsonl --workers "$1" >> $L 2>&1
  rc=$?
  m=$(missing)
  echo "$(date +%T) pass ended rc=$rc missing ${m:-?}" >> $L
  [ "$m" = "0" ] && break
  failed=$((failed + 1))
  sleep 30
done
echo "$(date +%T) MAIN_DONE missing ${m:-?}" >> $L
touch $R/logs/MAIN_DONE
