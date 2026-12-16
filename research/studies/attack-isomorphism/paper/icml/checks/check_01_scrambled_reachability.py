#!/usr/bin/env python3
"""Check 01 (Review item 1): Reachability and 'it stays in' on 56 named-source BN items."""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
import bench_items as B

PROMPTS = ROOT / "bench/essence/prompts.jsonl"
rows = [json.loads(l) for l in PROMPTS.read_text().splitlines() if l.strip()]

def parse_states_start_rules(prompt):
    m_st = re.search(r"It has these states:\s*(.+?)\.\s*It starts in \"([^\"]+)\"\.", prompt)
    states = re.findall(r'"([^"]+)"', m_st.group(1))
    start = m_st.group(2)
    rules = []
    for m in re.finditer(r'\d+\.\s*When in "([^"]+)", if (.+?), it (moves to|stays in) "([^"]+)"\.', prompt):
        rules.append((m.group(1), m.group(2), m.group(3), m.group(4)))
    return states, start, rules

def reachable(start, target, rules):
    adj = {}
    for s, _, _, d in rules:
        adj.setdefault(s, set()).add(d)
    seen = {start}
    stack = [start]
    while stack:
        cur = stack.pop()
        if cur == target:
            return True
        for nxt in adj.get(cur, ()):
            if nxt not in seen:
                seen.add(nxt)
                stack.append(nxt)
    return False

items_by_id = {k: B.load(k) for k in B.ITEMS}
named_bn = {k for k, it in items_by_id.items() if it.get("proto") and B.has_b(k)}
print(f"Named-source BN items: {len(named_bn)}")

# Map item -> bad state index from numbered original W prompt, then map to BN original W state list
bad_idx = {}
for r in rows:
    if r["version"] == "N" and r["kind"] == "orig" and r["task"] == "W":
        st, _, _ = parse_states_start_rules(r["prompt"])
        m_bad = re.search(r'The process must never reach "([^"]+)"\.', r["prompt"])
        bad_idx[r["item"]] = st.index(m_bad.group(1))

bn_bad_name = {}
for r in rows:
    if r["version"] == "BN" and r["kind"] == "orig" and r["task"] == "W":
        st, _, _ = parse_states_start_rules(r["prompt"])
        bn_bad_name[r["item"]] = st[bad_idx[r["item"]]]

for kind in ("orig", "patched", "scrambled"):
    l3_rows = [r for r in rows if r["version"] == "BN" and r["kind"] == kind and r["task"] == "L3" and r["item"] in named_bn]
    reach_cnt = 0
    stays_cnt = 0
    for r in l3_rows:
        st, start, rules = parse_states_start_rules(r["prompt"])
        target = bn_bad_name[r["item"]]
        if reachable(start, target, rules):
            reach_cnt += 1
        if "it stays in" in r["prompt"]:
            stays_cnt += 1
        if r["item"] == "G_rollback" and kind == "scrambled":
            print(f"G_rollback scrambled start={start!r}, target={target!r}")
            for idx, ru in enumerate(rules, 1):
                if ru[0] == start and ru[3] == target:
                    print(f"  DIRECT HIT rule {idx}: {ru[0]!r} -> {ru[3]!r}")
    print(f"BN L3 {kind:9s} ({len(l3_rows)} items): target reachable = {reach_cnt}/{len(l3_rows)}, 'it stays in' = {stays_cnt}/{len(l3_rows)}")
