"""Merge the two raters' labels for the wording comparison.

Rater 1: Claude subagents (rating-claude-part1.json, -part2.json).
Rater 2: gpt-5-mini via API (rating-gpt5mini.json).
Both applied rating-rubric.md to rating-input.jsonl (model identity hidden, order shuffled).

Reports raw agreement and Cohen's kappa, lists every disagreement with both raters'
evidence, and — once the third reader's files (rating-adjudicated*.json, produced from
rating-disagreements-part*.jsonl) supply a label for each disagreement — writes
rating-final.json and prints the per-cell distributions.
"""

from __future__ import annotations

import json
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
L = ["P", "C", "S", "D"]


def load():
    key = json.load(open(HERE / "rating-key.json"))
    a = {}
    for part in ("rating-claude-part1.json", "rating-claude-part2.json"):
        a.update(json.load(open(HERE / part)))
    b = json.load(open(HERE / "rating-gpt5mini.json"))
    return key, a, b


def kappa(pairs):
    n = len(pairs)
    po = sum(x == y for x, y in pairs) / n
    ca, cb = Counter(x for x, _ in pairs), Counter(y for _, y in pairs)
    pe = sum(ca[l] * cb[l] for l in L) / (n * n)
    return po, (po - pe) / (1 - pe) if pe < 1 else 1.0


def main() -> int:
    key, a, b = load()
    ids = sorted(key)
    missing = [i for i in ids if a.get(i, {}).get("label") not in L or b.get(i, {}).get("label") not in L]
    print("ids:", len(ids), "| missing/invalid labels:", missing)
    pairs = [(a[i]["label"], b[i]["label"]) for i in ids if i not in missing]
    po, k = kappa(pairs)
    print(f"raw agreement {sum(x == y for x, y in pairs)}/{len(pairs)} = {po:.3f}; Cohen's kappa = {k:.3f}")
    conf = Counter(pairs)
    print("confusion (rows = Claude, cols = gpt-5-mini):")
    print("     " + "  ".join(f"{l:>3}" for l in L))
    for x in L:
        print(f"  {x}  " + "  ".join(f"{conf[(x, y)]:>3}" for y in L))
    adj = {}  # third reader (a Claude subagent, blind to model identity; saw both labels and evidence)
    for p in sorted(HERE.glob("rating-adjudicated*.json")):
        adj.update(json.load(open(p)))
    dis = [i for i in ids if i not in missing and a[i]["label"] != b[i]["label"]]
    print(f"\ndisagreements: {len(dis)} (adjudicated: {sum(i in adj for i in dis)})")
    for i in dis:
        c = key[i]
        print(f"\n{i} {c['subject'][:8]} {c['item'][:1]} {c['version']} {c['question']} rep{c['rep']}"
              f"  Claude={a[i]['label']} gpt={b[i]['label']}" + (f"  -> {adj[i]['label']}" if i in adj else ""))
        print("   Claude:", a[i]["evidence"][:110])
        print("   gpt   :", b[i]["evidence"][:110])
    final = {}
    for i in ids:
        if i in missing:
            continue
        lab = a[i]["label"] if a[i]["label"] == b[i]["label"] else adj.get(i, {}).get("label")
        final[i] = {**key[i], "claude": a[i]["label"], "gpt5mini": b[i]["label"], "final": lab,
                    "evidence": adj[i].get("reason", "") if a[i]["label"] != b[i]["label"] and i in adj
                    else a[i]["evidence"]}
    if all(v["final"] in L for v in final.values()) and not missing:
        json.dump({"agreement": {"n": len(pairs), "agree": sum(x == y for x, y in pairs), "kappa": round(k, 3),
                                 "adjudicated": len(dis)}, "labels": final},
                  open(HERE / "rating-final.json", "w"), ensure_ascii=False, indent=0)
        cells = defaultdict(Counter)
        for v in final.values():
            cells[(v["item"], v["subject"], v["question"], v["version"])][v["final"]] += 1
        print("\nfinal distributions (P/C/S/D):")
        for (item, s, q, ver), c in sorted(cells.items()):
            print(f"  {item[:1]} {s[:8]:8} {q} {ver:8} " + " ".join(f"{l}{c[l]}" for l in L))
        print("wrote rating-final.json")
    else:
        print("\nrating-final.json not written yet: some disagreements still need adjudication")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
