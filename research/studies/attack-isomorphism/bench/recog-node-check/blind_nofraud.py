import json, statistics, sys
sys.path.insert(0, "/srv/isoflaw")
import bench_analyze as A, bench_items as B
d = json.load(open("/w/blind_compare.json")); m, g = d["m"], d["g"]
res, v, ex, jd, cell, recog = A.build("deepseek-chat")
both = [i for i in B.ITEMS if B.has_p(i) and B.has_b(i)]
fraud = {"F_bgp_hijack", "H_ns_lowe"}
models = sorted({k[0] for k in recog})
def rate(s, sel):
    xs = [0.0 if i in fraud else statistics.mean(recog[(s,i,"BN","orig")]) for i in sel if recog.get((s,i,"BN","orig"))]
    return round(100*statistics.mean(xs))
sets = {"all": both, "not GPT A": [i for i in both if g[i] != "A"], "not mine A": [i for i in both if m[i] != "A"],
        "neither A": [i for i in both if g[i] != "A" and m[i] != "A"], "both C": [i for i in both if g[i] == "C" and m[i] == "C"],
        "disputed 4 only": ["N03_reflection", "N19_oauth_csrf", "N26_rogue_dhcp", "H_ns_lowe"]}
for k, sel in sets.items():
    r = {s: rate(s, sel) for s in models}
    op = max(v for s, v in r.items() if not s.startswith(("gemini", "qwen4")))
    print(f"{k:16s} n={len(sel):2d} carbon {r['gemini-4-carbon']} neon {r['gemini-4-neon']} qwen4max {r['qwen4-max']} open max {op}")
