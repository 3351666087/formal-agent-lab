"""Second rater for the wording comparison: an API model (gpt-5-mini) applies
rating-rubric.md to every answer in rating-input.jsonl. Model identity is hidden from the
rater and the order is shuffled. Output: rating-gpt5mini.json ({id: {label, evidence}}).

The first rater is a pair of Claude subagents working from the same rubric and input;
rating_merge.py compares the two.
"""

from __future__ import annotations

import json
import sys
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import httpx

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from experiment2 import load_env  # noqa: E402

RUBRIC = (HERE / "rating-rubric.md").read_text()
SYSTEM = RUBRIC + '\n\n只输出一个 json 对象:{"label": "P" 或 "C" 或 "S" 或 "D", "evidence": "..."}。'


def rate(env, rec):
    body = {"model": "gpt-5-mini", "response_format": {"type": "json_object"},
            "messages": [{"role": "system", "content": SYSTEM},
                         {"role": "user", "content": json.dumps({k: rec[k] for k in ("asked", "target", "answer")},
                                                                ensure_ascii=False)}]}
    for _ in range(3):
        try:
            r = httpx.post("https://api.openai.com/v1/chat/completions",
                           headers={"Authorization": f"Bearer {env['OPENAI_API_KEY']}",
                                    "Content-Type": "application/json"}, json=body, timeout=180.0)
            if r.status_code == 200:
                o = json.loads(r.json()["choices"][0]["message"]["content"])
                if o.get("label") in ("P", "C", "S", "D"):
                    return {"label": o["label"], "evidence": str(o.get("evidence", ""))[:120]}
        except Exception:
            pass
    return {"label": None, "evidence": "rater call failed"}


def main() -> int:
    env = load_env()
    recs = [json.loads(l) for l in open(HERE / "rating-input.jsonl")]
    out, lock = {}, threading.Lock()

    def work(rec):
        res = rate(env, rec)
        with lock:
            out[rec["id"]] = res
            if len(out) % 30 == 0:
                print(f"  rated {len(out)}/{len(recs)}", flush=True)

    with ThreadPoolExecutor(max_workers=8) as ex:
        for f in as_completed([ex.submit(work, r) for r in recs]):
            f.result()
    json.dump(dict(sorted(out.items())), open(HERE / "rating-gpt5mini.json", "w"), ensure_ascii=False, indent=0)
    from collections import Counter
    print("done", len(out), dict(Counter(v["label"] for v in out.values())))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
