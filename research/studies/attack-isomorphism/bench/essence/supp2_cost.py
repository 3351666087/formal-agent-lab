"""Spend of the second supplement on Bailian (bench/analysis-plan.md, Amendment 2026-12-14 I), from the token counts
in bench/essence/supp2/*.jsonl at list price (CNY per million tokens in / out, read 2026-12-13 and 2026-12-14; thinking
tokens are billed as output; Qwen 4 Max at the Batch Chat half price where the row says so, else at the real-time
price). A subject name with "@" is priced as the model before the "@". Gemma on the Gemini API is not billed.

  python bench/essence/supp2_cost.py            # table
  python bench/essence/supp2_cost.py --spent    # one number: CNY spent so far
"""
import collections
import glob
import json
import sys

P = {"qwen3.5-27b": (0.6, 4.8), "qwen3.8-27b": (3, 12), "qwen3.6-27b": (3, 18), "qwen3.5-35b-a3b": (0.4, 3.2),
     "qwen3.6-35b-a3b": (1.8, 10.8), "qwen4-max": (10, 30)}
a = collections.defaultdict(lambda: [0, 0.0, 0, 0])  # (file part, subject, answer number) -> answers, CNY, tokens out, failed
for f in sorted(glob.glob("bench/essence/supp2/*.jsonl")):
    for line in open(f):
        try:
            r = json.loads(line)
        except ValueError:
            continue
        x = a[(r.get("version"), r["subject"], r.get("rep"))]
        if not r.get("ok"):
            x[3] += 1
            continue
        pi, po = P.get(r["subject"].split("@")[0], (0, 0))
        if r.get("backend") == "bailian-batch-chat":
            pi, po = pi / 2, po / 2
        u = r.get("usage") or {}
        out = (u.get("output_tokens") or 0) + (u.get("reasoning_tokens") or 0)
        x[0] += 1
        x[1] += ((u.get("prompt_tokens") or 0) * pi + out * po) / 1e6
        x[2] += out
spent = sum(x[1] for x in a.values())
if "--spent" in sys.argv:
    print(f"{spent:.2f}")
    raise SystemExit
for (v, s, rep), x in sorted(a.items(), key=str):
    print(f"{v:3} {s:26} answer {rep}: {x[0]:4} ok, {x[3]:3} failed, CNY {x[1]:7.2f}" + (f", {x[2] / x[0]:6.0f} tokens out" if x[0] else ""))
print(f"spent CNY {spent:.2f}")
