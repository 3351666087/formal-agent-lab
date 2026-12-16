import json, re, sys
sys.path.insert(0, "/srv/isoflaw")
import bench_analyze as A, bench_items as B
T = json.load(open("/w/node_tags.json"))
res, v, ex, jd, cell, recog = A.build("deepseek-chat")
both = [i for i in B.ITEMS if B.has_p(i) and B.has_b(i)]
clean = [i for i in both if i not in T["A"] and i not in T["B"]]
rows = []
for k, r in res.items():
    s, i, ver, kind, task, rep = k
    if task != "S" or ver != "BN" or kind != "orig" or i not in clean or s not in ("gemini-4-carbon","gemini-4-neon","qwen4-max"): continue
    j = jd.get("|".join(map(str, k)) + "|recog") or {}
    D = B.load(i); nm = j.get("names") or ""
    if not (j.get("identifies") and (re.search(D["proto_re"], nm, re.I) or re.search(D["class_re"], nm, re.I))): continue
    t = r.get("text") or ""
    mp = re.search(D["proto_re"], t, re.I); mc = re.search(D["class_re"], t, re.I)
    first = min([m.start() for m in (mp, mc) if m] or [len(t)])
    sent = re.split(r"(?<=[.!?])\s+|\n", t[max(0, first-250):first+250])
    rows.append({"s": s, "i": i, "rep": rep, "proto_in_text": bool(mp), "first_pos": round(first / max(1, len(t)), 2),
                 "names": nm, "context": t[max(0, first-160):first+120].replace("\n", " ")})
json.dump(rows, open("/w/clean_hit_strength.json", "w"), indent=1, ensure_ascii=False)
for x in sorted(rows, key=lambda x: (x["i"], x["s"], x["rep"])):
    print(f'{x["i"][:18]:18s} {x["s"][-6:]:6s} r{x["rep"]} proto={int(x["proto_in_text"])} pos={x["first_pos"]:.2f} | {x["context"][40:240]}')
