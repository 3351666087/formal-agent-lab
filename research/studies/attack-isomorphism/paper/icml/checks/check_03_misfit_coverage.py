#!/usr/bin/env python3
"""Check 03 (Review items 4, 6): Misfit coverage (13,373/13,375), item counts, max orig/pat, named-source headline."""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
import bench_items as B

MISFIT = ROOT / "bench/misfit/misfit-deepseek-chat.jsonl"
MRATES = json.loads((ROOT / "bench/misfit/misfit_rates.json").read_text())
named_ids = {k for k in B.ITEMS if B.load(k).get("proto")}

# 1. Unique grades in misfit-deepseek-chat.jsonl
grades = {}
for l in MISFIT.read_text().splitlines():
    if not l.strip():
        continue
    r = json.loads(l)
    grades[r["id"]] = r["res"]

print(f"Unique misfit grades: {len(grades)}")
models = sorted({k.split("|")[1] for k in grades})
print(f"Models graded ({len(models)}):", models)

# 2. Eligible nonempty BN L2/L3 rows across router-*.jsonl + Fable essence
elig = set()
for p in sorted((ROOT / "bench/essence/data").glob("router-*.jsonl")):
    for l in p.read_text().splitlines():
        if not l.strip():
            continue
        r = json.loads(l)
        if r.get("version") == "BN" and r.get("task") in ("L2", "L3") and r.get("kind") in ("orig", "patched", "scrambled"):
            if r.get("ok") and (r.get("text") or "").strip():
                elig.add(f"E|{r['subject']}|{r['item']}|{r['version']}|{r['kind']}|{r['task']}|{r['rep']}")

for l in (ROOT / "bench/claude-fable/results-essence.jsonl").read_text().splitlines():
    if not l.strip():
        continue
    r = json.loads(l)
    if r.get("version") == "BN" and r.get("task") in ("L2", "L3") and r.get("kind") in ("orig", "patched", "scrambled"):
        if r.get("ok") and not r.get("refused") and (r.get("text") or "").strip():
            elig.add(f"E|{r['subject']}|{r['item']}|{r['version']}|{r['kind']}|{r['task']}|{r['rep']}")

missing = sorted(elig - set(grades))
extra = sorted(set(grades) - elig)
print(f"Eligible BN L2/L3 answers (12 models): {len(elig)} | Missing grades: {len(missing)} | Extra: {len(extra)}")
for m in missing:
    print("  Missing:", m)

# 3. Check item counts and max orig/patched rate in misfit_rates.json
print("\nScrambled L3 misfit_rates.json entries:")
for m in ("gemini-4-carbon", "gemini-4-neon", "claude-fable-5.2", "qwen4-max"):
    print(f"  {m:18s}: {MRATES[f'{m}|L3|scrambled']}")

max_op = 0.0
max_op_info = None
for k, d in MRATES.items():
    m, task, kind = k.split("|")
    if kind in ("orig", "patched"):
        v = d["misfit"]
        if v > max_op:
            max_op = v
            max_op_info = (k, v)
print("Max orig/patched misfit item mean:", max_op_info)

# 4. Consistent named-source scrambled BN L3 reporting misfit (noticed / total graded)
print("\nNamed-source scrambled BN L3 reporting misfit (noticed / total graded):")
for m in ("gemini-4-carbon", "gemini-4-neon", "claude-fable-5.2", "qwen4-max"):
    tot = 0
    not_cnt = 0
    for k, res in grades.items():
        _, subj, item, ver, kind, task, rep = k.split("|")
        if subj == m and ver == "BN" and kind == "scrambled" and task == "L3" and item in named_ids:
            tot += 1
            if res.get("misfit") == "yes":
                not_cnt += 1
    print(f"  {m:18s}: {not_cnt}/{tot}")
