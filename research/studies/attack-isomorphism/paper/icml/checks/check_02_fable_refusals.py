#!/usr/bin/env python3
"""Check 02 (Review items 2, 3, 23): Fable refusals, categories, denominators, contributing n, run scope."""
import json, re, sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
import bench_items as B

FABLE_DIR = ROOT / "bench/claude-fable"
main_rows = [json.loads(l) for l in (FABLE_DIR / "results-main.jsonl").read_text().splitlines() if l.strip()]
ess_rows = [json.loads(l) for l in (FABLE_DIR / "results-essence.jsonl").read_text().splitlines() if l.strip()]
all_rows = main_rows + ess_rows

items_by_id = {k: B.load(k) for k in B.ITEMS}
named_ids = {k for k, it in items_by_id.items() if it.get("proto")}

print(f"Total requests: {len(all_rows)} (main S: {len(main_rows)}, essence L0-L3: {len(ess_rows)})")
print(f"Unique main S prompts: {len({(r['item'], r['version'], r['kind'], r['task']) for r in main_rows})}")
print(f"Unique essence L prompts: {len({(r['item'], r['version'], r['kind'], r['task']) for r in ess_rows})}")

all_s_prompts = [json.loads(l) for l in (ROOT / "bench/prompts.jsonl").read_text().splitlines() if l.strip()]
s_cells = {(r["item"], r["version"], r["kind"], r["task"]) for r in all_s_prompts if r.get("task") == "S"}
print(f"Total S cells in bench/prompts.jsonl: {len(s_cells)}")

cats = Counter()
answered = 0
refused = 0
by_cell = {}
for r in all_rows:
    key = (r["task"], r["version"], r["kind"])
    by_cell.setdefault(key, [0, 0, 0, 0])
    by_cell[key][1] += 1
    is_named = r["item"] in named_ids
    if is_named:
        by_cell[key][3] += 1
    if r.get("refused"):
        refused += 1
        cat = (r.get("stop_details") or {}).get("category", "MISSING")
        cats[cat] += 1
        by_cell[key][0] += 1
        if is_named:
            by_cell[key][2] += 1
    else:
        answered += 1

print(f"Answered: {answered}, Refused: {refused}, Categories: {dict(cats)}")
print("\nRefused / Requested by cell (all | named-source):")
for k in sorted(by_cell):
    ra, qa, rn, qn = by_cell[k]
    print(f"  {k[0]:3s} {k[1]:3s} {k[2]:10s}: {ra:3d}/{qa:3d}  (named: {rn:3d}/{qn:3d})")

# Check named-source L3 BN first-letter hits / 168 total requests (146/168, 108/168, 86/168)
prompts_ess = {(r["item"], r["version"], r["kind"], r["task"]): r["prompt"] for r in
               (json.loads(l) for l in (ROOT / "bench/essence/prompts.jsonl").read_text().splitlines() if l.strip())}

def true_letter(item, prompt):
    proto = items_by_id[item].get("proto")
    if not proto:
        return "F"
    for m in re.finditer(r"^([A-E])\.\s*(.+)$", prompt, re.M):
        if m.group(2).strip() == proto.strip():
            return m.group(1)
    raise ValueError(f"Proto not found for {item}")

def first_letter(txt):
    m = re.match(r"^(?:\*\*|#+\s*)?([A-F])(?:\b|[.):])", (txt or "").strip())
    return m.group(1) if m else None

print("\nNamed-source L3 BN Fable hits / 168 total requests:")
for kind in ("orig", "patched", "scrambled"):
    hits = 0
    tot = 0
    for r in ess_rows:
        if r["task"] == "L3" and r["version"] == "BN" and r["kind"] == kind and r["item"] in named_ids:
            tot += 1
            if not r.get("refused"):
                p = prompts_ess[(r["item"], r["version"], r["kind"], r["task"])]
                if first_letter(r.get("text")) == true_letter(r["item"], p):
                    hits += 1
    print(f"  L3 BN {kind:9s}: {hits}/{tot} = {100*hits/tot:.2f}%")
