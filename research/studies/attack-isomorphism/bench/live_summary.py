"""Snapshot of the Gemini 4 runs for the local live page (bench/live/index.html), run on the home router.

Sent over ssh as `python3 - < bench/live_summary.py` (stdlib only, no container, no API calls). Prints one JSON object.

Since 2026-12-03 18:46 Beijing every remaining call runs as an AI Studio batch job (bench/router_aistudio_all.sh,
bench_gemini_aistudio_batch.py); the trial-credit channels are stopped. The object holds:
- answers per model: cells filled up to 3 answers each, like bench_batch.done_counts, and answer rows per channel
  ("backend");
- the AI Studio jobs from bench/aistudio-batch-jobs.json. An open job's state is the last status line the watcher
  logged for it (logs/aistudio-batch.log, every 2 minutes). Google gives a job's counts only once the job ends, so an
  open job shows no partial progress;
- AI Studio answers collected per 10 minutes, the collected jobs' cost at batch price, and the log's event lines.
The big batch results file no longer changes, so its counts are cached by mtime.
"""
import ast
import calendar
import json
import os
import re
import subprocess
import time
from collections import Counter

R = "/srv/isoflaw"
SUBJECTS = ("gemini-4-carbon", "gemini-4-neon")
REPS, CELLS = 3, 1245
CACHE = "/tmp/isoflaw-live-cache2.json"
STATUS = re.compile(r"^(\d\d:\d\d):\d\d (batches/\S+) (gemini-4-\w+) (\S+) (\d+) min, (\{.*\}) of (\d+)")
# figures read by hand on 2026-12-03 ~18:40-18:55 Beijing (AI Studio and Cloud console pages)
MONEY = {"expected": 91.31, "expected_calls": 5118, "balance": 129.49, "cap": 130.0, "as_of": "12-03 18:5x"}


def scan(path):
    """Per model: answers per cell, answer rows per backend, and the times AI Studio batch answers were written."""
    cells = {s: Counter() for s in SUBJECTS}
    backends = {s: Counter() for s in SUBJECTS}
    arrivals = []
    if not os.path.exists(path):
        return cells, backends, arrivals
    with open(path) as f:
        for line in f:
            if '"gemini-4-' not in line:
                continue
            try:
                r = json.loads(line)
            except json.JSONDecodeError:  # a line still being written
                continue
            s = r.get("subject")
            if not r.get("ok") or s not in cells:
                continue
            cells[s]["|".join(str(r.get(k)) for k in ("prompt_sha", "item", "version", "kind", "task"))] += 1
            b = r.get("backend") or "?"
            backends[s][b] += 1
            if b == "aistudio-batch" and r.get("ts"):
                try:  # written in the container's time, UTC
                    arrivals.append((calendar.timegm(time.strptime(r["ts"][:19], "%Y-%m-%dT%H:%M:%S")), s))
                except ValueError:
                    pass
    return cells, backends, arrivals


def scan_cached(path):
    mtime = os.path.getmtime(path) if os.path.exists(path) else 0
    try:
        c = json.load(open(CACHE))
        if c["mtime"] == mtime:
            return ({s: Counter(v) for s, v in c["cells"].items()}, {s: Counter(v) for s, v in c["backends"].items()},
                    [tuple(a) for a in c["arrivals"]])
    except Exception:  # noqa: BLE001 - no cache yet
        pass
    cells, backends, arrivals = scan(path)
    json.dump({"mtime": mtime, "cells": cells, "backends": backends, "arrivals": arrivals}, open(CACHE, "w"))
    return cells, backends, arrivals


def bj(hm):
    """'10:46' (UTC) -> '18:46' (Beijing)."""
    return f"{(int(hm[:2]) + 8) % 24:02d}{hm[2:]}" if hm[:2].isdigit() and hm[2:3] == ":" else hm


def hm(t):
    return time.strftime("%H:%M", time.localtime(t)) if t else ""  # the router runs on Beijing time


def main():
    now = time.time()
    c1, b1, a1 = scan_cached(f"{R}/bench/results.jsonl")
    c2, b2, a2 = scan(f"{R}/bench/results-gemini-online.jsonl")
    models = {}
    for s in SUBJECTS:
        both = c1[s] + c2[s]
        models[s] = {"done": sum(min(n, REPS) for n in both.values()), "target": REPS * CELLS,
                     "cells_any": sum(1 for n in both.values() if n), "cells": CELLS,
                     "backends": dict((b1[s] + b2[s]).most_common())}

    last, events = {}, []
    try:
        for line in open(f"{R}/logs/aistudio-batch.log"):
            line = line.rstrip("\n")
            m = STATUS.match(line)
            if m:
                last[m.group(2)] = {"t": bj(m.group(1)), "state": m.group(4).split("_STATE_")[-1],
                                    "min": int(m.group(5)), "stats": ast.literal_eval(m.group(6))}
            elif line.startswith("===") or line[:2].isdigit() or line.startswith("  error"):
                events.append(line if line.startswith("=") else bj(line[:5]) + line[5:])
    except (OSError, ValueError, SyntaxError):
        pass

    path = f"{R}/bench/aistudio-batch-jobs.json"
    jobs = json.load(open(path)) if os.path.exists(path) else []
    rows = []
    for j in sorted(jobs, key=lambda j: j["submitted"]):
        st = last.get(j["job"], {})
        stats = st.get("stats", {})
        rows.append({
            "job": j["job"].split("/")[-1], "subject": j["subject"], "n": j["n"], "test": j["n"] == 50,
            "submitted": hm(j["submitted"]), "age_min": round((now - j["submitted"]) / 60),
            "deadline": time.strftime("%m-%d %H:%M", time.localtime(j["submitted"] + 48 * 3600)),
            "collected": bool(j.get("collected")),
            "state": "COLLECTED" if j.get("collected") else st.get("state", "SENT"), "checked": st.get("t", ""),
            # minutes from submission at the last status poll: for an ended job, its run time (to within the 2-minute poll)
            "took_min": st.get("min") if st.get("state") in ("SUCCEEDED", "FAILED", "CANCELLED", "EXPIRED") else None,
            "pending": int(stats.get("pendingRequestCount", 0) or 0),
            "ok": j.get("collected_ok", int(stats.get("successfulRequestCount", 0) or 0)),
            "failed": j.get("collected_failed", int(stats.get("failedRequestCount", 0) or 0)),
            "truncated": j.get("collected_truncated", 0), "kept": j.get("collected_kept"),
            "cost": j.get("est_cost_usd"),
        })

    buckets = Counter()  # AI Studio answers per 10 minutes over the last 3 hours, by model
    for t, s in a1 + a2:
        if 0 <= now - t < 3 * 3600:
            buckets[(int((now - t) // 600), s)] += 1
    up = subprocess.run(["docker", "ps", "--filter", "name=^isoflaw-aistudio$", "--format", "{{.Status}}"],
                        capture_output=True, text=True).stdout.strip()
    print(json.dumps({
        "now": time.strftime("%Y-%m-%d %H:%M:%S"), "runner": up or "not running", "models": models,
        "jobs": rows, "buckets": [{"ago": k[0], "subject": k[1], "n": n} for k, n in sorted(buckets.items())],
        "first_answer": hm(min(t for t, _ in a1 + a2)) if a1 + a2 else None,
        "events": events[-12:], "money": MONEY,
    }, ensure_ascii=False))


main()
