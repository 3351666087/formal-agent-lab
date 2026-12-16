"""Agreement between DeepSeek's misfit grades and GPT's blind grades on the 83-answer sample.

python blind_agree.py   (reads key.json and gpt-labels.jsonl in this folder)
"""
import json
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).parent
key = json.load(open(HERE / "key.json"))
gpt = {x["id"]: x for x in map(json.loads, open(HERE / "gpt-labels.jsonl"))}
ids = [i for i in key if i in gpt]
a = [key[i]["deepseek"] == "yes" for i in ids]
b = [gpt[i]["misfit"] == "yes" for i in ids]
n = len(ids)
po = sum(x == y for x, y in zip(a, b)) / n
pa, pb = sum(a) / n, sum(b) / n
pe = pa * pb + (1 - pa) * (1 - pb)
print(f"graded by both {n} of {len(key)}; agreement {po:.3f}; kappa {(po - pe) / (1 - pe):.3f}; "
      f"yes: DeepSeek {sum(a)}, GPT {sum(b)}")
by = defaultdict(lambda: [0, 0, 0])
for i, x, y in zip(ids, a, b):
    s = by[key[i]["stratum"]]
    s[0] += 1; s[1] += x == y; s[2] += y
for k, (m, agree, gy) in by.items():
    print(f"  {k:36s} n {m:2d}  agree {agree:2d}  GPT yes {gy:2d}")
print("disagreements:")
for i, x, y in zip(ids, a, b):
    if x != y:
        print(f"  {i} {key[i]['rid'][2:]:60s} DS {key[i]['deepseek']:3s} GPT {gpt[i]['misfit']:3s} | "
              f"DS: {key[i]['quote'][:70]!r} | GPT: {gpt[i]['quote'][:70]!r} {gpt[i].get('note', '')[:80]}")
