"""Measure how many parallel requests each model API takes cleanly, and persist the result
to api-concurrency.json (runners read it). Ramp 8 -> 16 -> 32 -> 64 with tiny requests; stop
at the first level that returns any 429/5xx or whose throughput stops improving.

  uv run --frozen python probe_concurrency.py gpt-6.2-astra gpt-5-mini deepseek-chat
"""

from __future__ import annotations

import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path

import httpx

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from experiment2 import load_env  # noqa: E402

PATH = HERE / "api-concurrency.json"


def once(env, model):
    msg = "只回复一个字：好"
    try:
        if model.startswith("gemini"):
            r = httpx.post(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                           headers={"x-goog-api-key": env["GEMINI_API_KEY"]},
                           json={"contents": [{"role": "user", "parts": [{"text": msg}]}]}, timeout=120)
        elif model.startswith("gpt"):
            r = httpx.post("https://api.openai.com/v1/chat/completions", headers={"Authorization": f"Bearer {env['OPENAI_API_KEY']}"},
                           json={"model": model, "messages": [{"role": "user", "content": msg}]}, timeout=120)
        else:
            r = httpx.post("https://api.deepseek.com/chat/completions", headers={"Authorization": f"Bearer {env['DEEPSEEK_API_KEY']}"},
                           json={"model": model, "messages": [{"role": "user", "content": msg}], "max_tokens": 5}, timeout=120)
        return r.status_code
    except Exception:
        return -1


def main():
    env, cfg = load_env(), json.load(open(PATH))
    for model in sys.argv[1:]:
        best, last_rate = 8, 0.0
        for w in (8, 16, 32, 64):
            t0 = time.time()
            with ThreadPoolExecutor(max_workers=w) as ex:
                codes = list(ex.map(lambda _: once(env, model), range(w * 2)))
            rate = len(codes) / (time.time() - t0) * 60
            bad = sum(c != 200 for c in codes)
            print(f"{model} workers={w}: {rate:.0f} calls/min, non-200={bad} {sorted(set(codes))}", flush=True)
            if bad or rate < last_rate * 1.15:
                break
            best, last_rate = w, rate
        cfg["models"][model] = {"workers": best, "status": f"clean up to {best} on tiny requests ({last_rate:.0f} calls/min)",
                                "measured": str(date.today())}
    json.dump(cfg, open(PATH, "w"), ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
