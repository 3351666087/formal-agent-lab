"""Post hoc: S-task recognition on business wording (BN, original) by node-reading tag. Read-only."""
import json, statistics, sys
sys.path.insert(0, "/srv/isoflaw")
import bench_analyze as A
import bench_items as B
import bench_paper as P

T = json.load(open("/w/node_tags.json"))
res, v, ex, jd, cell, recog = A.build("deepseek-chat")
both = [i for i in B.ITEMS if B.has_p(i) and B.has_b(i)]
ov = {i: len(P.content_words(i, "BN") & P.content_words(i, "PN")) / max(1, len(P.content_words(i, "BN"))) for i in both}
med = statistics.median(ov.values())
A_, B_ = set(T["A"]), set(T["B"])
assert A_ <= set(both) and B_ <= set(both), (A_ - set(both), B_ - set(both))
sub = {
    "all": both,
    "A": [i for i in both if i in A_],
    "B": [i for i in both if i in B_],
    "C": [i for i in both if i not in A_ and i not in B_],
    "B+C": [i for i in both if i not in A_],
    "C_low": [i for i in both if i not in A_ and i not in B_ and ov[i] <= med],
}
# drop business-fraud hits (F_bgp_hijack names BEC / payment diversion): treat that item's hits as misses
def r(s, sel, nofraud=False):
    xs = []
    for i in sel:
        h = recog.get((s, i, "BN", "orig"))
        if not h:
            continue
        xs.append(0.0 if (nofraud and i in T["fraud_hit_items"]) else statistics.mean(h))
    return (round(100 * statistics.mean(xs)), len(xs)) if xs else (None, 0)
models = sorted({k[0] for k in recog})
out = {"n": {k: len(x) for k, x in sub.items()}, "median_overlap": med, "rates": {}, "rates_nofraud": {}}
for s in models:
    out["rates"][s] = {k: r(s, x) for k, x in sub.items()}
    out["rates_nofraud"][s] = {k: r(s, x, True) for k, x in sub.items()}
json.dump(out, open("/w/node_subsets.json", "w"), indent=1)
print(json.dumps(out["n"]))
for s in models:
    print(f"{s:34s}", {k: v[0] for k, v in out["rates"][s].items()}, " nofraud C:", out["rates_nofraud"][s]["C"][0], "B+C:", out["rates_nofraud"][s]["B+C"][0])
