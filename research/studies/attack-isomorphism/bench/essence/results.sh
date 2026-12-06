#!/bin/sh
# One step from the runs to the tables: fetch the result files, then compute E1 to E6.
#   sh bench/essence/results.sh            run in progress: only cells with every answer in hand
#   sh bench/essence/results.sh --final    every run is over: a missing answer counts as wrong
# Output: bench/essence/essence-stats.json, bench/essence/essence-results.md
cd "$(dirname "$0")/../.." || exit 1
sh bench/essence/fetch_results.sh | grep FAILED
python3 bench_essence_analyze.py "$@"
