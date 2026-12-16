"""Cost of the essence block on Bailian, from the token counts in the result files and the list prices (CNY per 1,000
tokens in / out, read 2026-12-06; Qwen 4 Max at the Batch Chat half price; thinking tokens are billed as output).
Projection for the whole block: per-task mean cost x the task's 3 x cells. A task with no answers yet borrows the mean
of W (for F) or of L2 (for L0, L1) and is marked with *.

  python bench/essence/bailian_cost.py            # table
  python bench/essence/bailian_cost.py --spent    # one number: CNY spent so far, all paid models
"""
import collections
import glob
import json
import sys

P = {"qwen3.5-27b": (0.0006, 0.0048), "qwen3.8-27b": (0.003, 0.012), "qwen3.6-27b": (0.003, 0.018),
     "qwen3.5-35b-a3b": (0.0004, 0.0032), "qwen3.6-35b-a3b": (0.0018, 0.0108), "qwen4-max": (0.005, 0.015),
     "deepseek-r1-distill-qwen-1.5b": (0, 0)}
CELLS = {"W": 778, "F": 336, "L3": 404, "L2": 277, "L0": 139, "L1": 69}
BORROW = {"F": "W", "L0": "L2", "L1": "L2", "L3": "L2", "L2": "L3"}
a = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0.0, 0]))
err = collections.Counter()
for f in glob.glob("bench/essence/results-q*.jsonl") + glob.glob("bench/essence/results-r1*.jsonl"):
    for line in open(f):
        try:
            r = json.loads(line)
        except Exception:
            continue
        if not r.get("ok"):
            err[r["subject"]] += 1
            continue
        u = r.get("usage") or {}
        ci, co = P[r["subject"]]
        out = (u.get("output_tokens") or 0) + (u.get("reasoning_tokens") or 0)
        x = a[r["subject"]][r["task"]]
        x[0] += 1
        x[1] += ((u.get("prompt_tokens") or 0) * ci + out * co) / 1000
        x[2] += out
spent = sum(x[1] for t in a.values() for x in t.values())
if "--spent" in sys.argv:
    print(f"{spent:.2f}")
    raise SystemExit
total = 0.0
for s in sorted(a):
    t = a[s]
    n = sum(x[0] for x in t.values())
    got = sum(x[1] for x in t.values())
    full, parts = 0.0, []
    for task, cells in CELLS.items():
        src = task if task in t else BORROW[task] if BORROW[task] in t else "W"
        if src not in t:
            continue
        mean = t[src][1] / t[src][0]
        full += mean * cells * 3
        parts.append(f"{task}{'' if src == task else '*'} {t[src][2] / t[src][0]:.0f}tok")
    total += full
    print(f"{s:30} ok={n:5} err={err[s]:3} spent {got:6.2f}  whole block ~{full:6.1f}  left ~{full - got:6.1f} | " + ", ".join(parts))
print(f"all models: spent CNY {spent:.2f}, whole block ~CNY {total:.0f}, still to pay ~CNY {total - spent:.0f}")
