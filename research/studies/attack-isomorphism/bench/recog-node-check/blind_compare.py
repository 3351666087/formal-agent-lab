"""Compare my node tags with GPT's blind tags, and recompute S recognition (BN, original) by GPT's groups. Read-only."""
import json, statistics, sys
from collections import Counter
sys.path.insert(0, "/srv/isoflaw")
import bench_analyze as A
import bench_items as B

mine = json.load(open("/w/node_tags.json"))
gpt = {x["item"]: x for x in map(json.loads, open("/w/gpt_tags.jsonl"))}
both = [i for i in B.ITEMS if B.has_p(i) and B.has_b(i)]
assert set(gpt) == set(both), (set(both) - set(gpt), set(gpt) - set(both))
m = {i: "A" if i in mine["A"] else "B" if i in mine["B"] else "C" for i in both}
g = {i: gpt[i]["group"] for i in both}

def kappa(x, y, labels):
    n = len(both); po = sum(x[i] == y[i] for i in both) / n
    pe = sum((sum(x[i] == l for i in both) / n) * (sum(y[i] == l for i in both) / n) for l in labels)
    return round(po, 3), round((po - pe) / (1 - pe), 3)

print("mine", Counter(m.values()), "gpt", Counter(g.values()))
print("3-way agreement, kappa", kappa(m, g, "ABC"))
mA = {i: "A" if m[i] == "A" else "x" for i in both}; gA = {i: "A" if g[i] == "A" else "x" for i in both}
print("A vs not-A agreement, kappa", kappa(mA, gA, "Ax"))
print("disagreements:")
for i in both:
    if m[i] != g[i]:
        print(f"  {i:26s} mine {m[i]}  gpt {g[i]}  | {gpt[i]['evidence'][:90]!r} | {gpt[i]['note'][:120]}")
print("gpt known_scheme:", {i: gpt[i]["scheme_name"] for i in both if gpt[i]["known_scheme"]})

res, v, ex, jd, cell, recog = A.build("deepseek-chat")
models = sorted({k[0] for k in recog})
def rate(s, sel, drop=()):
    xs = [0.0 if i in drop else statistics.mean(recog[(s, i, "BN", "orig")]) for i in sel if recog.get((s, i, "BN", "orig"))]
    return round(100 * statistics.mean(xs)) if xs else None
scheme = {i for i in both if gpt[i]["known_scheme"]}
sets = {
    "all": (both, ()),
    "gpt A": ([i for i in both if g[i] == "A"], ()),
    "gpt C": ([i for i in both if g[i] == "C"], ()),
    "gpt B+C": ([i for i in both if g[i] != "A"], ()),
    "gpt C, scheme items' hits dropped": ([i for i in both if g[i] == "C"], scheme),
    "both readers C": ([i for i in both if g[i] == "C" and m[i] == "C"], ()),
    "either reader A removed": ([i for i in both if g[i] != "A" and m[i] != "A"], ()),
}
out = {}
for k, (sel, drop) in sets.items():
    out[k] = {"n": len(sel), **{s: rate(s, sel, drop) for s in models}}
    print(f"{k:36s} n={len(sel):2d}", {s: out[k][s] for s in ("gemini-4-carbon", "gemini-4-neon", "qwen4-max")},
          "open max", max(out[k][s] or 0 for s in models if not s.startswith(("gemini", "qwen4"))))
json.dump({"m": m, "g": g, "rates": out}, open("/w/blind_compare.json", "w"), indent=1)
