"""What the essence block costs on Gemini 4 Carbon and Neon, from the price sample (answer 0 of every 10th cell, both
models, AI Studio Batch API, collected 2026-12-06 13:18 Beijing). Cost per call at the batch price, counting answers
cut off at the 32,768-token cap (billed in full, then sent again). Three plans:
  A  the whole block: every cell 3 answers
  B  W and F cells 3 answers; core association cells (L2 and L3 on BN orig, L3 on N orig) 3 answers; other L cells 1 answer
  C  W and F cells 3 answers; core association cells 3 answers; no other L cells
Bootstrap over the sampled calls within model and task (L1 is drawn from L1 and L2 together: 5 and 6 calls of its
own). A cut-off call costs its tokens and is redrawn until an answer comes. Prints the mean and the 95th and 99.9th
percentile of the money still to pay (what the sample already paid for is taken off).
"""
import collections
import json
import random

HALF = {"gemini-4-carbon": (2.0, 10.0), "gemini-4-neon": (1.5, 7.5)}
CELLS = {"W": 778, "F": 336, "L3": 404, "L2": 277, "L0": 139, "L1": 69}
CORE = {"L2": 69, "L3": 139}  # L2 BN orig; L3 BN orig + N orig


def cost(s, u):
    pi, po = HALF[s]
    return (u["prompt_tokens"] * pi + (u["output_tokens"] + u["reasoning_tokens"]) * po) / 1e6


def core(r):
    return r["task"] in ("W", "F") or (r["task"], r["version"], r["kind"]) in {("L2", "BN", "orig"), ("L3", "BN", "orig"), ("L3", "N", "orig")}


ok = collections.defaultdict(list)   # (subject, task) -> costs of answers
cut = collections.defaultdict(list)  # (subject, task) -> costs of cut-off calls
paid = {"A": 0.0, "B": 0.0, "C": 0.0}
for line in open("bench/essence/results-gemini.jsonl"):
    r = json.loads(line)
    c = cost(r["subject"], r["usage"])
    ok[(r["subject"], r["task"])].append(c)
    paid["A"] += c
    paid["B"] += c
    paid["C"] += c if core(r) else 0
for line in open("bench/essence/gemini-batch-truncated.jsonl"):
    r = json.loads(line)
    cut[(r["subject"], r["call"][3])].append(cost(r["subject"], r["usage"]))
sunk = sum(map(sum, ok.values())) + sum(map(sum, cut.values()))


def calls(plan):
    n = {"W": CELLS["W"] * 3, "F": CELLS["F"] * 3}
    for t in ("L0", "L1", "L2", "L3"):
        c = CORE.get(t, 0)
        n[t] = {"A": CELLS[t] * 3, "B": c * 3 + (CELLS[t] - c), "C": c * 3}[plan]
    return n


def pool(s, t):
    ts = ("L1", "L2") if t == "L1" else (t,)
    return [("ok", c) for x in ts for c in ok[(s, x)]] + [("cut", c) for x in ts for c in cut[(s, x)]]


def draw(rng, p):
    """Mean cost of one finished answer when calls are drawn from pool p (a cut-off call is paid and redrawn)."""
    b = [rng.choice(p) for _ in p]
    good = [c for k, c in b if k == "ok"]
    bad = [c for k, c in b if k == "cut"]
    if not good:
        return None
    return (sum(good) + sum(bad)) / len(good)


rng = random.Random(20261206)
print(f"sample: {sum(map(len, ok.values()))} answers, {sum(map(len, cut.values()))} cut off, ${sunk:.2f} paid")
for s in HALF:
    print(s, {t: f"{len(ok[(s, t)])}+{len(cut[(s, t)])}cut ${(sum(ok[(s, t)]) + sum(cut[(s, t)])) / max(1, len(ok[(s, t)])):.4f}" for t in CELLS})
for plan in "ABC":
    n = calls(plan)
    tot = []
    per = collections.defaultdict(list)
    for _ in range(20000):
        x = 0.0
        for s in HALF:
            y = 0.0
            for t, k in n.items():
                m = None
                while m is None:
                    m = draw(rng, pool(s, t))
                y += m * k
            per[s].append(y)
            x += y
        tot.append(x - paid[plan])
    tot.sort()
    q = lambda v, p: sorted(v)[int(len(v) * p)]
    print(f"plan {plan}: calls per model {sum(n.values())} | still to pay: mean ${sum(tot) / len(tot):.0f}, 95% ${q(tot, 0.95):.0f}, 99.9% ${q(tot, 0.999):.0f}"
          f" | per model mean " + ", ".join(f"{s.split('-')[-1]} ${sum(v) / len(v):.0f}" for s, v in per.items()))
