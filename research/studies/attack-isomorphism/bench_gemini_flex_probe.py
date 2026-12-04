"""One-off probe of Gemini 4 on the Gemini Developer API (AI Studio) Flex tier, with the user's own API key.

Added 2026-12-03 ~16:30 Beijing (user: "先试 5 条"). Flex is the Developer API's synchronous, best-effort tier at 50% of
the standard price (docs: ai.google.dev/gemini-api/docs/flex-inference, preview; Carbon and Neon listed): requests use
spare ("sheddable") capacity, target 1-15 minutes, and get 503 or 429 when there is none, with no fallback to Standard.
It is billed to the key's own project (env GEMINI_API_KEY); the trial credit does not apply.

Sends --n distinct missing calls once each, all at once, no retries, from the FRONT of the breadth-first queue (cells
with no answer yet first). The same calls also sit in the open Vertex batch jobs; if both answer, the extra answer
fills the next repetition or is dropped once the cell has 3. Kept answers go to results-gemini-online.jsonl under the
results lock with backend "aistudio-flex"; every raw response is also written to bench/flex-probe-raw.jsonl.

  python bench_gemini_flex_probe.py --subject gemini-4-neon --n 3
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bench_batch as B  # noqa: E402
import bench_gemini_deferred as D  # noqa: E402
import bench_gemini_online as G  # noqa: E402
from bench_env import load_env  # noqa: E402

URL = "https://generativelanguage.googleapis.com/v1beta/interactions"
RAW = HERE / "bench" / "flex-probe-raw.jsonl"
BACKEND = "aistudio-flex"


def main() -> int:
    import httpx
    ap = argparse.ArgumentParser()
    ap.add_argument("--subject", default="gemini-4-neon")
    ap.add_argument("--n", type=int, default=3)
    a = ap.parse_args()
    env = load_env()
    run = G.Runner(env, a.subject, 0, 1e9)
    run.rebuild()
    picks = list(dict.fromkeys(run.queue))[:a.n]
    hdr = {"x-goog-api-key": env["GEMINI_API_KEY"], "Content-Type": "application/json", "Api-Revision": "2026-05-20"}
    print(f"{time.strftime('%H:%M:%S')} {a.subject}: {len(picks)} Flex calls at once", flush=True)
    tally, cost = Counter(), [0.0]

    def one(job):
        k, s = job
        body = {"model": a.subject, "input": run.groups[s][0], "service_tier": "flex",
                "generation_config": {"max_output_tokens": B.GEN["maxOutputTokens"]}}
        t0 = time.time()
        try:
            r = httpx.post(URL, headers=hdr, json=body, timeout=1200)
        except Exception as e:  # noqa: BLE001 - report and move on
            tally["transport"] += 1
            print(f"{k} transport {type(e).__name__} after {time.time() - t0:.0f}s", flush=True)
            return
        with open(RAW, "a") as f:
            f.write(json.dumps({"subject": a.subject, "sha": s, "status_code": r.status_code, "seconds": round(time.time() - t0),
                                "body": r.json() if r.headers.get("content-type", "").startswith("application/json") else r.text[:2000]},
                               ensure_ascii=False) + "\n")
        if r.status_code != 200:
            tally[f"http {r.status_code}"] += 1
            print(f"{k} http {r.status_code} after {time.time() - t0:.0f}s {r.text[:200]!r}", flush=True)
            return
        d = r.json()
        rec = D.parse(d, a.subject, t0)
        rec["backend"] = BACKEND
        rec.pop("deferred_status", None)
        rec["service_tier"] = d.get("service_tier")
        u = rec["usage"]
        pi, po = D.HALF[a.subject]
        c = (u["prompt_tokens"] * pi + (u["output_tokens"] + u["reasoning_tokens"]) * po) / 1e6
        ok = d.get("status") == "completed" and rec["text"].strip()
        kept = run.write(s, rec) if ok else False
        tally["answered" if ok else f"status {d.get('status')}"] += 1
        cost[0] += c
        print(f"{k} {d.get('status')} tier={d.get('service_tier')} after {time.time() - t0:.0f}s, {len(rec['text'])} chars, "
              f"~${c:.3f}, {'kept' if kept else 'not kept'}", flush=True)

    with ThreadPoolExecutor(max(1, len(picks))) as ex:
        list(ex.map(one, enumerate(picks)))
    print(f"{time.strftime('%H:%M:%S')} done: {dict(tally)} | est. ${cost[0]:.3f} at half price", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
