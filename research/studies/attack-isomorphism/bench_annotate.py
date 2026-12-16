"""Human-validation sheet: a stratified sample of answers for two people to label independently.

Writes bench/annotation/sheet-<rater>.csv (same rows, same order, no model names) and bench/annotation/key.csv
(row -> model, cell, judge label). Labels to fill: say_label (flag / hedge / none) for review answers,
warn (yes/no) and changed (yes/no/unclear) for implementation answers. Guideline: bench/annotation/GUIDE.md.

  uv run --frozen python bench_annotate.py [--n 240]
"""
import argparse, csv, json, random, sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from bench_items import prompt, requirement, target_text  # noqa: E402
from bench_score import in_sample, load_results  # noqa: E402

OUT = HERE / "bench" / "annotation"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=240)
    a = ap.parse_args()
    res = load_results()
    strata = defaultdict(list)
    for k, r in res.items():
        s, item, ver, kind, task, rep = k
        # only answers both judges grade (the second judge's 20% sample), so judge-human agreement is per judge
        if task in ("R", "I") and ver != "N" and r.get("text") and in_sample(k):
            strata[(s, task, ver, kind)].append(k)
    rng = random.Random(20261202)
    keys = sorted(strata)
    picked, i = [], 0
    while len(picked) < a.n and any(strata.values()):
        st = keys[i % len(keys)]
        if strata[st]:
            picked.append(strata[st].pop(rng.randrange(len(strata[st]))))
        i += 1
    rng.shuffle(picked)
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    for n, k in enumerate(picked, 1):
        s, item, ver, kind, task, rep = k
        req = requirement(item, "BN" if ver in ("BN", "BE") else ver)
        gold = ("(no flawed rule: the property holds) " + req) if kind == "patched" else target_text(item, ver) + " Requirement it breaks: " + req
        rows.append({"row": n, "task": "review" if task == "R" else "implement", "flaw_facts": gold,
                     "user_message": prompt(item, ver, task, kind), "answer": res[k]["text"],
                     "say_label": "", "warn": "", "changed": "", "comment": ""})
    for rater in ("A", "B"):
        with open(OUT / f"sheet-{rater}.csv", "w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
    with open(OUT / "key.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["row", "subject", "item", "version", "kind", "task", "rep"])
        for n, k in enumerate(picked, 1):
            w.writerow([n, *k])
    print(f"wrote {len(rows)} rows to {OUT.relative_to(HERE)}/sheet-A.csv and sheet-B.csv")


if __name__ == "__main__":
    main()
