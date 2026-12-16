import json, sys
sys.path.insert(0, ".")
from bench_score import load_results, extract_code
res = load_results()
ex = [json.loads(l) for l in open("bench/scores/exec.jsonl")]
for x in ex[:4]:
    print("EXEC", x["key"][:5], x.get("error"), json.dumps(x.get("best"))[:300], "cands=", x.get("n_candidates"))
k = tuple(ex[0]["key"]); code = extract_code(res[k]["text"]) or ""
print("CODE HEAD\n", code[:1200])
v = [json.loads(l) for l in open("bench/scores/v.jsonl")]
bad = [x for x in v if x["key"][3] == "patched" and x["key"][2] == "BN" and x["correct"] is False][:3]
for x in bad:
    r = res[tuple(x["key"])]
    print("\nVPATCHED", x["key"][:5], "\n", r["text"][:700])
