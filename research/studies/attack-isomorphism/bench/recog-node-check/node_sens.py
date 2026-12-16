import json, statistics, sys
sys.path.insert(0, "/srv/isoflaw")
import bench_analyze as A, bench_items as B
T = json.load(open("/w/node_tags.json"))
res, v, ex, jd, cell, recog = A.build("deepseek-chat")
both = [i for i in B.ITEMS if B.has_p(i) and B.has_b(i)]
A_strict = {"N29_ntp_timeshift","N14_knob","N17_rolljam","N46_downgrade_mfa","N37_reentrancy","N06_kerberos_replay"}
fraud = set(T["fraud_hit_items"])
def r(s, sel):
    xs = [0.0 if i in fraud else statistics.mean(recog[(s,i,"BN","orig")]) for i in sel if recog.get((s,i,"BN","orig"))]
    return round(100*statistics.mean(xs))
sets = {"broad A removed (B+C)": [i for i in both if i not in T["A"]],
        "only 6 obvious A removed": [i for i in both if i not in A_strict],
        "broad A and B removed (C)": [i for i in both if i not in T["A"] and i not in T["B"]]}
for k, sel in sets.items():
    print(k, len(sel), {s: r(s, sel) for s in ("gemini-4-carbon","gemini-4-neon","qwen4-max","gemma-4-31b-it","qwen3.5-27b")})
