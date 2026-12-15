"""Spend of the fresh draw of the BN baseline on Bailian (bench/analysis-plan.md, Amendment 2026-12-15 K), from the
token counts in bench/essence/supp4/*.jsonl at list price (CNY per million tokens in / out, the prices of
bench/essence/supp3_cost.py; thinking tokens are billed as output). Gemma on the Gemini API is not billed.

  python bench/essence/supp4_cost.py            # table
  python bench/essence/supp4_cost.py --spent    # one number: CNY spent so far
"""
import collections
import glob
import json
import sys

P = {"qwen3.5-27b": (0.6, 4.8), "qwen3.8-27b": (3, 12), "qwen3.6-27b": (3, 18), "qwen3.5-35b-a3b": (0.4, 3.2),
     "qwen3.6-35b-a3b": (1.8, 10.8)}
a = collections.defaultdict(lambda: [0, 0.0, 0, 0])  # (subject, answer number) -> answers, CNY, tokens out, failed
for f in sorted(glob.glob("bench/essence/supp4/*.jsonl")):
    for line in open(f):
        try:
            r = json.loads(line)
        except ValueError:
            continue
        x = a[(r["subject"], r.get("rep"))]
        if not r.get("ok"):
            x[3] += 1
            continue
        pi, po = P.get(r["subject"], (0, 0))
        u = r.get("usage") or {}
        out = (u.get("output_tokens") or 0) + (u.get("reasoning_tokens") or 0)
        x[0] += 1
        x[1] += ((u.get("prompt_tokens") or 0) * pi + out * po) / 1e6
        x[2] += out
spent = sum(x[1] for x in a.values())
if "--spent" in sys.argv:
    print(f"{spent:.2f}")
    raise SystemExit
for (s, rep), x in sorted(a.items(), key=str):
    print(f"{s:26} answer {rep}: {x[0]:4} ok, {x[3]:3} failed, CNY {x[1]:7.2f}" + (f", {x[2] / x[0]:6.0f} tokens out" if x[0] else ""))
print(f"spent CNY {spent:.2f}")
