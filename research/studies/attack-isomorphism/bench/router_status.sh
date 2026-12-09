#!/bin/sh
# On the home router: progress of the API runner and the weight transfer.
R=/srv/isoflaw
docker ps -a --filter name=isoflaw --format '{{.Names}} {{.Status}}'
docker logs isoflaw-api 2>&1 | tail -3
python3 - <<'PY'
import json, collections
ok, err, last = collections.Counter(), collections.Counter(), {}
try:
    for l in open("/srv/isoflaw/bench/results.jsonl"):
        r = json.loads(l)
        (ok if r.get("ok") else err)[r["subject"]] += 1
        if not r.get("ok"):
            last[r["subject"]] = (r.get("error") or "")[:100]
except FileNotFoundError:
    pass
for s in sorted(set(ok) | set(err)):
    print(f"{s:32} ok={ok[s]:5} err={err[s]:4} {last.get(s, '')}")
PY
tail -3 $R/logs/weights.log 2>/dev/null
