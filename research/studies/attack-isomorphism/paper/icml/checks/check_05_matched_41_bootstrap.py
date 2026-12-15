#!/usr/bin/env python3
"""Check 05 (Review item 8): 41-item common-item non-A L3 comparison and bootstrap CIs."""
import json, random, re, sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
import bench_items as B

items_by_id = {k: B.load(k) for k in B.ITEMS}
tags = [json.loads(l) for l in (ROOT / "bench/recog-node-check/gpt-blind/tags.jsonl").read_text().splitlines() if l.strip()]
non_a = {r["item"] for r in tags if r["group"] != "A"}
print(f"GPT non-A items: {len(non_a)}")

prompts = {}
for l in (ROOT / "bench/essence/prompts.jsonl").read_text().splitlines():
    if not l.strip():
        continue
    r = json.loads(l)
    if r["version"] == "BN" and r["task"] == "L3" and r["kind"] in ("orig", "patched", "scrambled"):
        prompts[(r["item"], r["kind"])] = r["prompt"]

def true_letter(item, prompt):
    proto = items_by_id[item]["proto"]
    for m in re.finditer(r"^([A-E])\.\s*(.+)$", prompt, re.M):
        if m.group(2).strip() == proto.strip():
            return m.group(1)
    raise ValueError(item)

def parse_l3_first(txt):
    s = (txt or "").strip()
    m = re.match(r"^(?:\*\*|#+\s*|Option\s+|Answer:\s*)*([A-F])(?:\b|[.):])", s)
    return m.group(1) if m else None

data = defaultdict(lambda: defaultdict(list))

def ingest_router(path):
    for l in path.read_text().splitlines():
        if not l.strip():
            continue
        r = json.loads(l)
        if r["version"] == "BN" and r["task"] == "L3" and r["kind"] in ("orig", "patched", "scrambled"):
            if r["item"] not in non_a:
                continue
            if not r.get("ok") or not (r.get("text") or "").strip():
                continue
            corr = true_letter(r["item"], prompts[(r["item"], r["kind"])])
            hit = 1.0 if parse_l3_first(r["text"]) == corr else 0.0
            data[r["subject"]][(r["item"], r["kind"])].append(hit)

ingest_router(ROOT / "bench/essence/data/router-results-gemini.jsonl")
ingest_router(ROOT / "bench/essence/data/router-results-qwen4-max.jsonl")

for l in (ROOT / "bench/claude-fable/results-essence.jsonl").read_text().splitlines():
    if not l.strip():
        continue
    r = json.loads(l)
    if r["version"] == "BN" and r["task"] == "L3" and r["kind"] in ("orig", "patched", "scrambled"):
        if r["item"] not in non_a:
            continue
        if not r.get("ok") or r.get("refused") or not (r.get("text") or "").strip():
            continue
        corr = true_letter(r["item"], prompts[(r["item"], r["kind"])])
        hit = 1.0 if parse_l3_first(r["text"]) == corr else 0.0
        data["claude-fable-5.2"][(r["item"], r["kind"])].append(hit)

models = ["gemini-4-carbon", "gemini-4-neon", "claude-fable-5.2", "qwen4-max"]
kinds = ["orig", "patched", "scrambled"]

common = sorted(
    it for it in non_a
    if all(len(data[m][(it, k)]) >= 1 for m in models for k in kinds)
)
print(f"Common non-A items with >=1 returned L3 answer per model & kind: {len(common)}")

means = {m: {k: [sum(data[m][(it, k)]) / len(data[m][(it, k)]) for it in common] for k in kinds} for m in models}
for m in models:
    o = 100 * sum(means[m]["orig"]) / len(common)
    p = 100 * sum(means[m]["patched"]) / len(common)
    s = 100 * sum(means[m]["scrambled"]) / len(common)
    print(f"  {m:18s}: orig={o:.1f}%, patched={p:.1f}%, scrambled={s:.1f}%")

rng = random.Random(20261206)
n = len(common)
B = 10000
drops = {m: [means[m]["orig"][i] - means[m]["scrambled"][i] for i in range(n)] for m in models}
pairs = [
    ("gemini-4-carbon", "claude-fable-5.2"),
    ("gemini-4-carbon", "qwen4-max"),
    ("gemini-4-neon", "claude-fable-5.2"),
    ("gemini-4-neon", "qwen4-max"),
]
boot = {pair: [] for pair in pairs}
for _ in range(B):
    idxs = rng.choices(range(n), k=n)
    for m1, m2 in pairs:
        diff = sum(drops[m1][i] - drops[m2][i] for i in idxs) / n
        boot[(m1, m2)].append(100 * diff)

print("\nPaired original-to-scrambled drop differences (pp, 95% bootstrap CI):")
for pair in pairs:
    m1, m2 = pair
    est = 100 * sum(drops[m1][i] - drops[m2][i] for i in range(n)) / n
    sb = sorted(boot[pair])
    print(f"  {m1} - {m2}: {est:.1f} | [249,9749]=[{sb[249]:.1f}, {sb[9749]:.1f}] | [250,9750]=[{sb[250]:.1f}, {sb[9750]:.1f}]")
# Also check if sorting common differently or if there are duplicate draws in router-results-gemini.jsonl
for m in models:
    lens = sorted(set(len(data[m][(it, k)]) for it in common for k in kinds))
    print(f"  draw counts per (item, kind) for {m}: {lens}")
