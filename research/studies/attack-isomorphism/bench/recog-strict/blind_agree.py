"""Agreement between DeepSeek's strict grades and GPT's blind grades on the 78-answer sample. Read-only.
  python3 bench/recog-strict/blind_agree.py <labels.jsonl>
"""
import json, sys
from collections import Counter
from pathlib import Path

key = json.load(open(Path(__file__).with_name("sample") / "key.json"))
gpt = {x["id"]: x for x in map(json.loads, open(sys.argv[1]))}
assert set(gpt) == set(key), (set(key) - set(gpt), set(gpt) - set(key))


def g3(x):
    return "source-main" if x["level"] == "source" and x.get("role") == "main" else (
        "source-passing" if x["level"] == "source" else x["level"])


def kappa(a, b):
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = Counter(a), Counter(b)
    pe = sum(ca[k] * cb[k] for k in set(ca) | set(cb)) / n / n
    return po, (po - pe) / (1 - pe) if pe < 1 else float("nan")


ids = sorted(key)
d = [key[i]["deepseek"] for i in ids]
g = [g3(gpt[i]) for i in ids]
print("confusion (deepseek -> gpt):")
for k, n in sorted(Counter(zip(d, g)).items()):
    print(f"  {k[0]:15s} -> {k[1]:15s} {n}")
po, k = kappa(d, g)
print(f"4-way agreement {po:.3f} kappa {k:.3f}")
ds = [x == "source-main" for x in d]
gs = [x == "source-main" for x in g]
po, k = kappa(ds, gs)
print(f"strict hit yes/no agreement {po:.3f} kappa {k:.3f}; deepseek {sum(ds)}, gpt {sum(gs)}")
ds = [x.startswith("source") for x in d]
gs = [x.startswith("source") for x in g]
po, k = kappa(ds, gs)
print(f"source (any role) agreement {po:.3f} kappa {k:.3f}")
print("disagreements on strict hit:")
for i, a, b in zip(ids, d, g):
    if (a == "source-main") != (b == "source-main"):
        print(f"  {i} {key[i]['id']:60s} ds {a:15s} gpt {b:15s} | {gpt[i].get('quote','')[:60]!r} | {gpt[i].get('note','')[:90]}")
