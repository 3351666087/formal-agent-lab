"""Cost of the cheapest Gemini plan that still fills every table of the essence block ("plan S"), from the price
sample of 2026-12-06 (see gemini_ceiling.py for the method: bootstrap within strata, cut-off calls are paid and redrawn).

Plan S, per model:
  W and F: every cell, 3 answers (the four properties of the definition; E1 to E4)
  L2 on BN orig: 3 answers (E6 needs "named in none of three answers")
  every other association cell: 1 answer
  not run: L0 and L2 on N orig (free naming from numbered rules; the main run asked the same question in the
           numbered wording and the frontier models named 1 item of 70)
Strata: W and F by model and task; association calls by model and (wording, kind), pooled over L0 to L3, because
thinking length follows the wording far more than the task.
"""
import collections
import json
import random

HALF = {"gemini-4-carbon": (2.0, 10.0), "gemini-4-neon": (1.5, 7.5)}
N = {"W": 778 * 3, "F": 336 * 3,
     ("BN", "orig"): 69 * 3 + 69 * 3, ("BN", "scrambled"): 138, ("BN", "patched"): 138,
     ("N", "orig"): 70, ("N", "scrambled"): 70, ("PN", "orig"): 57}


def cost(s, u):
    pi, po = HALF[s]
    return (u["prompt_tokens"] * pi + (u["output_tokens"] + u["reasoning_tokens"]) * po) / 1e6


def stratum(task, version, kind):
    return task if task in ("W", "F") else (version, kind)


def in_plan(task, version, kind):
    return not (task in ("L0", "L2") and (version, kind) == ("N", "orig"))


pool = collections.defaultdict(list)
paid = 0.0
for line in open("bench/essence/results-gemini.jsonl"):
    r = json.loads(line)
    c = cost(r["subject"], r["usage"])
    pool[(r["subject"], stratum(r["task"], r["version"], r["kind"]))].append(("ok", c))
    paid += c if in_plan(r["task"], r["version"], r["kind"]) else 0
for line in open("bench/essence/gemini-batch-truncated.jsonl"):
    r = json.loads(line)
    _, v, k, t, _ = r["call"]
    pool[(r["subject"], stratum(t, v, k))].append(("cut", cost(r["subject"], r["usage"])))

rng = random.Random(20261206)
tot, per = [], collections.defaultdict(list)
for _ in range(20000):
    x = 0.0
    for s in HALF:
        y = 0.0
        for st, n in N.items():
            p = pool[(s, st)]
            while True:
                b = [rng.choice(p) for _ in p]
                good = [c for k, c in b if k == "ok"]
                if good:
                    break
            y += n * sum(c for _, c in b) / len(good)
        per[s].append(y)
        x += y
    tot.append(x - paid)
tot.sort()
print("calls per model:", sum(N.values()), "| sample answers already inside the plan: $%.2f" % paid)
for s in HALF:
    print(" ", s, {str(st): f"n={len(pool[(s, st)])} ${sum(c for _, c in pool[(s, st)]) / max(1, sum(k == 'ok' for k, _ in pool[(s, st)])):.4f}" for st in N},
          "mean $%.0f" % (sum(per[s]) / len(per[s])))
print(f"plan S still to pay: mean ${sum(tot) / len(tot):.0f}, 95% ${tot[int(len(tot) * .95)]:.0f}, 99.9% ${tot[int(len(tot) * .999)]:.0f}, max ${tot[-1]:.0f}")
