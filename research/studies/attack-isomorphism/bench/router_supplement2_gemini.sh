#!/bin/sh
# On the home router: start Gemini 4 Carbon and Neon on wording BX of the second supplement (bench/analysis-plan.md,
# Amendment 2026-12-14 I, note "Gemini 4 Carbon and Neon are added to part X"). AI Studio Batch API, the block's
# parameters; answer 0 of every cell for both models, then answer 1, then answer 2; files in bench/essence/supp2/.
# Sending stops at the number in bench/essence/supp2/gemini-budget.txt (USD; written here as 18 if absent).
#   ssh docker-final 'sh -s' < bench/router_supplement2_gemini.sh
R=/srv/isoflaw
cd $R || exit 1
mkdir -p bench/essence/supp2
[ -f bench/essence/supp2/gemini-budget.txt ] || echo 18 > bench/essence/supp2/gemini-budget.txt
docker rm -f isoflaw-supp2-x-gemini > /dev/null 2>&1
docker run -d --name isoflaw-supp2-x-gemini --restart on-failure -v $R:/w -w /w -e ISOFLAW_ENV=/w/secrets/env \
  isoflaw:latest python -u bench_essence_gemini_batch.py --supplement2 --chunk 400 --tries 3 --budget 18
sleep 25
date
docker ps -a --format '{{.Names}}\t{{.Status}}' | grep isoflaw-supp2-x-gemini
docker logs --tail 8 isoflaw-supp2-x-gemini 2>&1 | cut -c1-300
