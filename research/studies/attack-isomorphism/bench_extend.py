"""Redraw the school-cluster answers that were cut off by the token cap (6,144; 14,000 for R1-Distill-Qwen-7B) with a
larger cap (32,768 for Gemma 4 12B, as for the Gemma 4 models on the Gemini API; 31,232 for most models; less where a
T4's memory or the model's trained context is smaller; see LONG in bench_local.py).

At first only Gemma 4 12B, whose thinking ran into the cap on about 5% of its answers; from 2026-12-02 evening every
cluster model (user: "所有模型被截断的都补跑吧"). The API models are not redrawn: their caps already were the APIs'
maximum output. The cut-off answers cannot be resumed because their thinking text was not always
stored, so each one is redrawn by rejection sampling: draw with the larger cap and keep the first draw that runs past
the old cap. A draw that stops earlier would have finished under the old cap as well, so keeping only longer draws
gives each cut-off answer the distribution it would have had if the larger cap had been used from the start.

The kept draw is appended to bench/results-<model>.jsonl with the same key (the last ok row wins) and marked
"extended"; bench_score.py scores it again. Every draw is logged in bench/extend-log.jsonl. Runs on a separate
long-context server (bench/local-extend.json, written by bench_local.py); bench/cluster_run.py starts it once the
model's main run is done.

  python bench_extend.py --subject gemma-4-12b-it --dry
  python bench_extend.py --subject gemma-4-12b-it --workers 72
"""

from __future__ import annotations

import argparse
import json
import sys
import threading
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import os  # noqa: E402

if os.environ.get("ISOFLAW_BLOCK") == "essence":
    from bench_essence import prompt  # noqa: E402
else:
    from bench_items import prompt  # noqa: E402

CFG = json.loads((HERE / "bench" / "local-extend.json").read_text())
LOG = HERE / "bench" / "extend-log.jsonl"
KEY = ("subject", "item", "version", "kind", "task", "rep")


def sha(text):
    import hashlib
    return hashlib.sha256(text.encode()).hexdigest()[:16]


def todo(s):
    """Answers of s whose last ok row was cut off and that have not been redrawn (or given up on) yet."""
    last = {}
    for line in open(HERE / "bench" / f"results-{s}.jsonl"):
        try:
            r = json.loads(line)
        except ValueError:
            continue
        if r.get("ok"):
            last[tuple(r[k] for k in KEY)] = r
    final = set()
    if LOG.exists():
        for line in open(LOG):
            x = json.loads(line)
            if x.get("final"):
                final.add(tuple(x["key"]))
    return [r for k, r in last.items() if r.get("finish_reason") == "length" and not r.get("extended") and k not in final]


def draw(cfg, text, params):
    body = {"model": cfg["served_model"], "messages": [{"role": "user", "content": text}], **params}
    req = urllib.request.Request(cfg["base_url"].rstrip("/") + "/chat/completions", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    for attempt in range(4):
        t0 = time.time()
        try:
            # a 32,768-token draw can take most of an hour on a T4, plus time waiting for a slot
            with urllib.request.urlopen(req, timeout=4 * 3600) as r:
                d = json.loads(r.read())
            break
        except Exception as e:  # noqa: BLE001
            err = str(e)
            time.sleep(30 * (attempt + 1))
    else:
        return None, err
    ch = d["choices"][0]
    m = ch.get("message") or {}
    u = d.get("usage") or {}
    rt = (u.get("completion_tokens_details") or {}).get("reasoning_tokens", 0) or 0
    return {"ok": True, "text": m.get("content") or "", "model_returned": d.get("model"),
            "finish_reason": ch.get("finish_reason"), "blocked": False,
            "usage": {"prompt_tokens": u.get("prompt_tokens", 0), "output_tokens": u.get("completion_tokens", 0) - rt,
                      "reasoning_tokens": rt},
            "reasoning_chars": len(m.get("reasoning_content") or ""), "reasoning": m.get("reasoning_content") or "",
            "backend": "local",
            "latency_ms": round((time.time() - t0) * 1000)}, u.get("completion_tokens", 0)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--subject", required=True)
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--workers", type=int, default=0)
    a = ap.parse_args()
    s, cfg = a.subject, CFG[a.subject]
    rows = todo(s)
    print(f"to extend: {len(rows)}", flush=True)
    if a.dry or not rows:
        return 0
    lock, st = threading.Lock(), {"kept": 0, "gave_up": 0, "failed": 0, "draws": 0}
    res_fh, log_fh = open(HERE / "bench" / f"results-{s}.jsonl", "a"), open(LOG, "a")

    def log(x):
        with lock:
            log_fh.write(json.dumps(x) + "\n")
            log_fh.flush()

    def one(r):
        k = [r[x] for x in KEY]
        text = prompt(r["item"], r["version"], r["task"], r["kind"])
        if sha(text) != r["prompt_sha"]:
            log({"key": k, "final": True, "error": "prompt changed since the answer was drawn"})
            return
        params = {**r["params"], "max_tokens": cfg["max_tokens"]}
        for n in range(1, cfg["max_draws"] + 1):
            resp, tokens = draw(cfg, text, params)
            with lock:
                st["draws"] += 1
            if resp is None:
                log({"key": k, "draw": n, "error": tokens})
                with lock:
                    st["failed"] += 1
                return  # left for the next pass
            kept = tokens > cfg["cap"]
            log({"key": k, "draw": n, "tokens": tokens, "finish": resp["finish_reason"], "kept": kept, "final": kept})
            if kept:
                rec = {**{x: r[x] for x in KEY}, "prompt_sha": r["prompt_sha"], "params": params,
                       "ts": time.strftime("%Y-%m-%dT%H:%M:%S"), **resp,
                       "extended": {"from_cap": cfg["cap"], "draws": n, "replaces_ts": r["ts"]}}
                with lock:
                    res_fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
                    res_fh.flush()
                    st["kept"] += 1
                return
        # no draw ran past the old cap: keep the cut-off answer and report it
        log({"key": k, "final": True, "gave_up_after": cfg["max_draws"]})
        with lock:
            st["gave_up"] += 1

    with ThreadPoolExecutor(max_workers=a.workers or cfg["slots"]) as ex:
        for i, f in enumerate(as_completed([ex.submit(one, r) for r in rows]), 1):
            f.result()
            if i % 10 == 0:
                print(f"  {i}/{len(rows)} {st}", flush=True)
    print(f"finished {len(rows)}: {st}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
