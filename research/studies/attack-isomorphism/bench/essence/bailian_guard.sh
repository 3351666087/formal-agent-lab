#!/bin/sh
# On the home router: stop the paid Bailian containers of the essence block once their spend, worked out from the
# token counts at list price (bench/essence/bailian_cost.py --spent), reaches the cap in bench/essence/bailian-cap.txt
# (CNY). The cap file is read on every pass, so it can be raised while this runs. The same Alibaba Cloud account pays
# for a pay-as-you-go ECS, so the balance must not reach zero. The free model (R1-Distill-Qwen 1.5B) is left running.
# Log: bench/essence/bailian-guard.log. Written 2026-12-06.
R=/srv/isoflaw
cd $R || exit 1
while :; do
  CAP=$(cat bench/essence/bailian-cap.txt 2>/dev/null)
  S=$(docker run --rm -v $R:/w -w /w isoflaw:latest python bench/essence/bailian_cost.py --spent 2>/dev/null)
  echo "$(date +%F' '%T) spent ${S:-?} cap ${CAP:-?}"
  if [ -n "$S" ] && [ -n "$CAP" ] && [ "$(echo "$S $CAP" | awk '{print ($1 >= $2) ? 1 : 0}')" = 1 ]; then
    docker stop -t 5 isoflaw-essence-q4max isoflaw-essence-qwen-open
    echo "$(date +%F' '%T) cap reached: stopped the paid Bailian containers"
    break
  fi
  docker ps --format '{{.Names}}' | grep -qE 'isoflaw-essence-(q4max|qwen-open)' || { echo "$(date +%F' '%T) no paid container left"; break; }
  sleep 120
done
