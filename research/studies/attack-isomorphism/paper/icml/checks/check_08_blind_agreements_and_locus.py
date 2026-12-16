#!/usr/bin/env python3
"""Check 08 (Review items 18, 20): Strict blind sample, misfit blind sample, and locus hand audit."""
import json, re, sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
import bench_items as B
named_ids = {k for k in B.ITEMS if B.load(k).get("proto")}

# 1. Strict blind sample (item 18)
skey = json.loads((ROOT / "bench/recog-strict/sample/key.json").read_text())
tasks, vers, kinds = Counter(), Counter(), Counter()
for aid, info in skey.items():
    _, subj, item, ver, kind, task, rep = info["id"].split("|")
    tasks[task] += 1; vers[ver] += 1; kinds[kind] += 1
print(f"Strict blind sample n={len(skey)} | tasks={dict(tasks)} | versions={dict(vers)} | kinds={dict(kinds)}")
gpt_s = {json.loads(l)["id"]: json.loads(l) for l in (ROOT / "bench/recog-strict/sample/gpt-labels.jsonl").read_text().splitlines() if l.strip()}
rem, add = [], []
for aid, info in sorted(skey.items()):
    ds = (info["deepseek"] == "source-main")
    g = gpt_s[aid]
    gp = (g.get("level") == "source" and g.get("role") == "main")
    if ds and not gp: rem.append((aid, info["id"]))
    elif gp and not ds: add.append((aid, info["id"]))
print(f"Strict disagreements: {len(rem)} removals, {len(add)} additions")
print("  Removals:", rem)
print("  Additions:", add)

# 2. Misfit blind sample (item 18)
mkey = json.loads((ROOT / "bench/misfit/blind/key.json").read_text())
mgpt = {json.loads(l)["id"]: json.loads(l) for l in (ROOT / "bench/misfit/blind/gpt-labels.jsonl").read_text().splitlines() if l.strip()}
agree = ds_yes_gp_no = gp_yes_ds_no = 0
fable_ys = []
for mid, info in sorted(mkey.items()):
    ds = (info["deepseek"] == "yes")
    gp = (mgpt[mid]["misfit"] == "yes")
    if ds == gp: agree += 1
    elif ds and not gp: ds_yes_gp_no += 1
    else: gp_yes_ds_no += 1
    if info.get("stratum") == "fable scrambled yes, source":
        _, subj, item, ver, kind, task, rep = info["rid"].split("|")
        fable_ys.append((mid, task, item, item in named_ids, ds == gp))

n = len(mkey)
p0 = agree / n
p_ds = sum(1 for info in mkey.values() if info["deepseek"] == "yes") / n
p_gp = sum(1 for g in mgpt.values() if g["misfit"] == "yes") / n
pe = p_ds * p_gp + (1 - p_ds) * (1 - p_gp)
kappa = (p0 - pe) / (1 - pe)
print(f"\nMisfit blind: {agree}/{n} ({p0:.4f}), kappa={kappa:.3f}, ds_yes_gp_no={ds_yes_gp_no}, gp_yes_ds_no={gp_yes_ds_no}")
print(f"Fable 'fable scrambled yes, source' stratum (n={len(fable_ys)}): tasks={Counter(x[1] for x in fable_ys)}")
named_l3 = [x for x in fable_ys if x[1] == "L3" and x[3]]
print(f"  named-source L3 in that stratum: {len(named_l3)}, agreed={sum(x[4] for x in named_l3)}/{len(named_l3)}")

# 3. Locus stats, gap vs account-category agreement, 509 overlap, Fable blind check (item 20)
ls = json.loads((ROOT / "bench/essence/locus/locus-stats.json").read_text())
for grp in ("core", "all"):
    v = ls["validation"][grp]
    print(f"Locus validation[{grp}]: n={v['n']}, alarms={v['alarms']}, account_agree={v['account']}/{v['alarms']}, gap_agree={v['gap']}/{v['n']}")
rc = ls["readings"]["core"]
print(f"Locus core readings: n={rc['n']}, gap={rc['gap']}, assume={rc['assume']}, reframe={rc['reframe']}, located={rc['located']}, prior/same/later={rc['prior']}/{rc['same']}/{rc['later']}")

ll = [json.loads(l) for l in (ROOT / "bench/essence/locus/locus-labels.jsonl").read_text().splitlines() if l.strip()]
sub7 = {"qwen3.8-27b", "qwen3.6-27b", "qwen3.5-27b", "qwen3.6-35b-a3b", "qwen3.5-35b-a3b", "gemma-4-31b-it", "gemma-4-26b-a4b-it"}
d7 = [r for r in ll if r["subject"] in sub7 and r["version"] == "BN" and r["kind"] == "dangling" and r["out"] == "A"]
rem_c = sum(1 for r in d7 if r["cut_path"])
both_c = sum(1 for r in d7 if r["gap"] and r["license"] is not None)
ov_c = sum(1 for r in d7 if r["cut_path"] and r["gap"] and r["license"] is not None)
print(f"Locus 7-model BN dangling alarms: {len(d7)} | remainders={rem_c} | gap+license={both_c} | overlap={ov_c}")

ms = (ROOT / "bench/essence/locus/claude-check/my-sample.md").read_text()
hdrs = re.findall(r"^##\s+\d+\.\s+(.+)$", ms, re.M)
hand = [json.loads(l) for l in (ROOT / "bench/essence/locus/hand.jsonl").read_text().splitlines() if l.strip()]
hkeys = {(r["subject"], r["item"], r["rep"]): r["sample"] for r in hand}
overlaps = []
for h in hdrs:
    parts = [x.strip() for x in h.split("|")]
    if len(parts) >= 3:
        m = re.search(r"(\d+)", parts[2])
        if m and (parts[0], parts[1], int(m.group(1))) in hkeys:
            overlaps.append((parts[0], parts[1], int(m.group(1)), hkeys[(parts[0], parts[1], int(m.group(1)))]))
print(f"Fable locus blind read: {len(hdrs)} total headers, overlaps with hand.jsonl={overlaps}")
