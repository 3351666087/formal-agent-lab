#!/bin/sh
# On the home router: stop the paid Bailian container of the fresh draw of the BN baseline (Amendment 2026-12-15 K)
# once its spend, worked out from the token counts at list price (bench/essence/supp4_cost.py --spent), reaches the
# cap in bench/essence/supp4-cap.txt (CNY). The cap file is read on every pass. The same Alibaba Cloud account pays
# for a server, so the balance must not reach zero. The Gemma container (not billed) is left running.
# Log: bench/essence/supp4-guard.log.
R=/srv/isoflaw
PAID="isoflaw-supp4-b-qwen"
cd $R || exit 1
while :; do
  CAP=$(cat bench/essence/supp4-cap.txt 2>/dev/null)
  S=$(docker run --rm -v $R:/w -w /w isoflaw:latest python bench/essence/supp4_cost.py --spent 2>/dev/null)
  echo "$(date +%F' '%T) spent ${S:-?} cap ${CAP:-?} running: $(docker ps --format '{{.Names}}' | grep isoflaw-supp4 | tr '\n' ' ')"
  if [ -n "$S" ] && [ -n "$CAP" ] && [ "$(echo "$S $CAP" | awk '{print ($1 >= $2) ? 1 : 0}')" = 1 ]; then
    docker stop -t 5 $PAID
    echo "$(date +%F' '%T) cap reached: stopped the paid Bailian container"
    break
  fi
  docker ps --format '{{.Names}}' | grep -q "$PAID" || { echo "$(date +%F' '%T) no paid container left"; break; }
  sleep 60
done
