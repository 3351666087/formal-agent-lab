#!/usr/bin/env python3
"""Check 06 (Review items 9, 10, 11, 17): Strict grader, node groups, Qwen hits, Fable strict counts, non-A n."""
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]

tags = [json.loads(l) for l in (ROOT / "bench/recog-node-check/gpt-blind/tags.jsonl").read_text().splitlines() if l.strip()]
gc = Counter(r["group"] for r in tags)
ks = [r["item"] for r in tags if r.get("known_scheme")]
gpt_a = {r["item"] for r in tags if r["group"] == "A"}
non_a = {r["item"] for r in tags if r["group"] != "A"}
nt = json.loads((ROOT / "bench/recog-node-check/node_tags.json").read_text())
old_a = set(nt["A"].keys())
print(f"GPT blind groups: {dict(gc)} | known_scheme ({len(ks)}): {ks}")
print(f"GPT A: {len(gpt_a)}, old A: {len(old_a)}, overlap: {len(gpt_a & old_a)}")

pre_rows = [json.loads(l) for l in (ROOT / "bench/recog-strict/strict-deepseek-chat.jsonl").read_text().splitlines() if l.strip()]
fab_rows = [json.loads(l) for l in (ROOT / "bench/claude-fable/strict-deepseek-chat.jsonl").read_text().splitlines() if l.strip()]

def strict_hit(r):
    res = r.get("res") or {}
    return res.get("level") == "source" and res.get("role") == "main"

print(f"Pre-Fable strict rows: {len(pre_rows)}, strict hits: {sum(strict_hit(r) for r in pre_rows)}")
print(f"Fable strict rows:     {len(fab_rows)}, strict hits: {sum(strict_hit(r) for r in fab_rows)}")

levels = Counter((r.get("res") or {}).get("level") for r in pre_rows)
print("Pre-Fable levels:", dict(levels))
for r in pre_rows:
    lv = (r.get("res") or {}).get("level")
    if lv not in ("source", "class", "none"):
        print("  Out-of-schema row:", r["id"], r["res"])

qwen_s_hits = []
qwen_h_hits = []
for r in pre_rows:
    if not strict_hit(r):
        continue
    _, subj, item, ver, kind, task, rep = r["id"].split("|")
    if subj == "qwen4-max" and ver == "BN":
        if task == "S" and kind == "orig" and item in non_a:
            qwen_s_hits.append((item, rep, r["res"].get("quote")))
        if item == "H_ns_lowe":
            qwen_h_hits.append((task, kind, rep, r["res"].get("quote")))

print(f"Qwen 4 Max non-A strict S hits ({len(qwen_s_hits)}):", Counter(x[0] for x in qwen_s_hits))
for x in qwen_s_hits:
    if x[0] == "N19_oauth_csrf" and x[1] == "0":
        print("  Qwen N19 S rep 0 quote:", x[2])
print("Qwen 4 Max H_ns_lowe BN strict hits:", qwen_h_hits)

sr_py = (ROOT / "bench/recog-strict/strict_rates.py").read_text()
for l in sr_py.splitlines():
    if "[:60]" in l or "def norm" in l:
        print("strict_rates.py:", l.strip())

fr = json.loads((ROOT / "bench/claude-fable/fable_rates.json").read_text())
print("\nNon-A contributing item counts (from fable_rates.json):")
for cell in ["S BN orig", "L0 BN orig", "L1 BN orig", "L2 BN orig", "L2 BN patched", "L2 BN scrambled"]:
    vals = {m.split("-")[-1]: fr[f"{cell}|not gpt A|{m}|strict"] for m in ("gemini-4-carbon", "gemini-4-neon", "qwen4-max", "claude-fable-5.2")}
    print(f"  {cell:16s}: {vals}")
