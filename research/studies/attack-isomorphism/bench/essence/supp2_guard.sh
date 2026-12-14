#!/bin/sh
# On the home router: stop the paid Bailian containers of the second supplement (Amendment 2026-12-14 I) once their
# spend, worked out from the token counts at list price (bench/essence/supp2_cost.py --spent), reaches the cap in
# bench/essence/supp2-cap.txt (CNY). The cap file is read on every pass. The same Alibaba Cloud account pays for a
# pay-as-you-go ECS, so the balance must not reach zero. The Gemma container (not billed) is left running.
# Log: bench/essence/supp2-guard.log.
R=/srv/isoflaw
PAID="isoflaw-supp2-think-qwen isoflaw-supp2-think-q4max isoflaw-supp2-x-qwen isoflaw-supp2-x-q4max"
cd $R || exit 1
while :; do
  CAP=$(cat bench/essence/supp2-cap.txt 2>/dev/null)
  S=$(docker run --rm -v $R:/w -w /w isoflaw:latest python bench/essence/supp2_cost.py --spent 2>/dev/null)
  echo "$(date +%F' '%T) spent ${S:-?} cap ${CAP:-?} running: $(docker ps --format '{{.Names}}' | grep isoflaw-supp2 | tr '\n' ' ')"
  if [ -n "$S" ] && [ -n "$CAP" ] && [ "$(echo "$S $CAP" | awk '{print ($1 >= $2) ? 1 : 0}')" = 1 ]; then
    docker stop -t 5 $PAID
    echo "$(date +%F' '%T) cap reached: stopped the paid Bailian containers"
    break
  fi
  docker ps --format '{{.Names}}' | grep -qE 'isoflaw-supp2-(think-qwen|think-q4max|x-qwen|x-q4max)' || { echo "$(date +%F' '%T) no paid container left"; break; }
  sleep 60
done
