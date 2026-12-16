"""One-off probe of Vertex Priority PayGo for Gemini 4 Carbon on global.

Added 2026-12-03 (user approved a 20-call test: "可以"). Priority PayGo is the online tier served ahead of Standard
PayGo at a higher per-token price (Google's docs give no multiplier; a third-party price index says 1.8x standard).
It is not reserved capacity: with no spare capacity a request is downgraded to Standard and billed at Standard;
usageMetadata.trafficType says which (ON_DEMAND_PRIORITY or ON_DEMAND). Rejected calls (429) are not billed.

Sends --n distinct missing calls once each, --workers at a time, no retries, with the two Priority headers. The calls
come from the back of the breadth-first queue, so the probe does not race the Standard-PayGo runner
(bench_gemini_online.py), which works from the front. Answers are kept like that runner's (results-gemini-online.jsonl,
under the same lock), with backend "vertex-priority" when served at priority and "vertex-online" when downgraded.

  python bench_gemini_priority_probe.py --n 20 --workers 4

2026-12-03 ~18:30 Beijing (user: "我允许贵的调用方式来提高成功率，多贵都可以，能用赠金就行"): the second trial account's
credit may now go to dearer channels. --loc picks the endpoint (global, or the us / eu multi-regions, which serve
Gemini 4 at about 10% more) and --tier standard sends plain Standard PayGo direct calls instead of Priority. Answers
record the location. The calls come from the back of the queue; the Deferred runner works from the front.
"""

from __future__ import annotations

import argparse
import sys
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bench_batch as B  # noqa: E402
import bench_gemini_online as G  # noqa: E402
import bench_run as BR  # noqa: E402
from bench_env import load_env  # noqa: E402

PRIORITY = {"X-Vertex-AI-LLM-Request-Type": "shared", "X-Vertex-AI-LLM-Shared-Request-Type": "priority"}
FACTOR = 1.8  # assumed Priority price over Standard (third-party figure, not on Google's docs page)
BLOCKED = {"3aa6e2b6676a3d81"}  # N43_dns_rebinding PN R: Gemini 4 blocks it at input on every channel


def main() -> int:
    import httpx
    ap = argparse.ArgumentParser()
    ap.add_argument("--subject", default="gemini-4-carbon")
    ap.add_argument("--n", type=int, default=20)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--loc", default="global", choices=["global", "us", "eu"])
    ap.add_argument("--tier", default="priority", choices=["priority", "standard"])
    a = ap.parse_args()
    env = load_env()
    run = G.Runner(env, a.subject, 0, 1e9)
    run.rebuild()
    picks = []
    for s in reversed(run.queue):
        if s not in picks and s not in BLOCKED:
            picks.append(s)
        if len(picks) == a.n:
            break
    url = (f"{B.api_base(a.loc)}/v1/projects/{B.env_project(env)}/locations/{a.loc}/"
           f"publishers/google/models/{a.subject}:generateContent")
    extra = PRIORITY if a.tier == "priority" else {}
    print(f"{time.strftime('%H:%M:%S')} {a.subject}: {len(picks)} calls, {a.workers} at a time, {a.tier}, {a.loc}",
          flush=True)
    tally, cost, lat = Counter(), [0.0], []

    def one(job):
        k, s = job
        body = {"contents": [{"role": "user", "parts": [{"text": run.groups[s][0]}]}], "generationConfig": B.GEN}
        t0 = time.time()
        try:
            r = httpx.post(url, headers={**B.hdr(env), **extra}, json=body, timeout=900)
        except Exception as e:  # noqa: BLE001 - report and move on
            tally["transport"] += 1
            print(f"{k:2d} transport {type(e).__name__} after {time.time() - t0:.0f}s", flush=True)
            return
        if r.status_code != 200:
            tally[f"http {r.status_code}"] += 1
            print(f"{k:2d} http {r.status_code} after {time.time() - t0:.0f}s {r.text[:160]!r}", flush=True)
            return
        d = r.json()
        tt = (d.get("usageMetadata") or {}).get("trafficType")
        prio = tt == "ON_DEMAND_PRIORITY"
        rec = BR._gemini_parse(d, t0, "vertex-priority" if prio else G.BACKEND)
        rec["traffic_type"] = tt
        rec["location"] = a.loc
        c = G.cost(a.subject, rec["usage"]) * (FACTOR if prio else 1) * (1.1 if a.loc != "global" else 1)
        kept = run.write(s, rec)
        tally[f"ok {tt}"] += 1
        cost[0] += c
        lat.append(time.time() - t0)
        print(f"{k:2d} ok {tt} after {time.time() - t0:.0f}s, ~${c:.3f}, {'kept' if kept else 'dropped (cell full)'}",
              flush=True)

    with ThreadPoolExecutor(a.workers) as ex:
        list(ex.map(one, enumerate(picks)))
    print(f"{time.strftime('%H:%M:%S')} done: {dict(tally)} | est. ${cost[0]:.2f} | "
          f"latency of answers {min(lat, default=0):.0f}-{max(lat, default=0):.0f}s", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
