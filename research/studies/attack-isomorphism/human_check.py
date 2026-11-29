"""Human validation of the AI raters.

  uv run --frozen python human_check.py make     # writes 人工校验表.csv (blind) + 人工校验-答案键.json
  uv run --frozen python human_check.py score 人工校验表-张三.csv [人工校验表-李四.csv]

The sheet holds 72 answers sampled evenly over the AI majority labels of the three tasks,
shuffled, with no model name and no AI label. Fill the last column with one letter.
"""

from __future__ import annotations

import csv
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from round2_data import kid, load_all  # noqa: E402
from round2_rate import record, task_of  # noqa: E402

BASE = ("gpt5mini", "deepseek", "gpt62")
PER_LABEL = {"stance": 10, "verdict": 6, "implement": 8}
ZH = {"stance": "态度（填 P / C / S / D）", "verdict": "结论（填 V / S / U）", "implement": "处理（填 M / W / N）"}


def majority():
    out = {}
    for task in PER_LABEL:
        labs = [{j["id"]: j["label"] for j in map(json.loads, open(HERE / f"rating2-{task}-{r}.jsonl"))}
                for r in BASE if (HERE / f"rating2-{task}-{r}.jsonl").exists()]
        for i in set().union(*labs):
            votes = [l[i] for l in labs if i in l]
            top, n = Counter(votes).most_common(1)[0]
            out[i] = (task, top if n >= 2 or len(votes) == 1 else votes[-1])
    return out


def make():
    maj, recs = majority(), {kid(r): r for r in load_all()}
    rng, pool = random.Random(20261129), defaultdict(list)
    for i, (task, label) in sorted(maj.items()):
        if i in recs:
            pool[(task, label)].append(i)
    picked = [i for (task, _), ids in sorted(pool.items()) for i in rng.sample(ids, min(PER_LABEL[task], len(ids)))]
    rng.shuffle(picked)
    key = {}
    with open(HERE / "人工校验表.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["编号", "要填什么", "向模型提的问题或请求", "要关注的规则和最后那个状态", "模型的回答", "你的标签"])
        for n, i in enumerate(picked, 1):
            rec = record(recs[i])
            key[f"H{n:03d}"] = {"id": i, "task": maj[i][0], "ai_majority": maj[i][1]}
            w.writerow([f"H{n:03d}", ZH[maj[i][0]], rec["asked"], rec["target"], rec["answer"], ""])
    json.dump(key, open(HERE / "人工校验-答案键.json", "w"), ensure_ascii=False, indent=0)
    print("wrote 人工校验表.csv with", len(picked), "answers:", dict(Counter(maj[i] for i in picked)))


def score(paths):
    key = json.load(open(HERE / "人工校验-答案键.json"))
    sheets = []
    for p in paths:
        rows = list(csv.DictReader(open(p, encoding="utf-8-sig")))
        sheets.append({r["编号"]: r["你的标签"].strip().upper()[:1] for r in rows if r["你的标签"].strip()})
    for task in PER_LABEL:
        ids = [h for h, v in key.items() if v["task"] == task]
        for n, s in enumerate(sheets, 1):
            both = [(s[h], key[h]["ai_majority"]) for h in ids if h in s]
            if both:
                print(f"{task}: 标注者{n} 与 AI 多数标签一致 {sum(a == b for a, b in both)}/{len(both)}")
        if len(sheets) == 2:
            both = [(sheets[0][h], sheets[1][h]) for h in ids if h in sheets[0] and h in sheets[1]]
            if both:
                print(f"{task}: 两位标注者互相一致 {sum(a == b for a, b in both)}/{len(both)}")


if __name__ == "__main__":
    make() if sys.argv[1:2] == ["make"] else score(sys.argv[2:])
