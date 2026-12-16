#!/usr/bin/env python3
"""Check 04 (Review items 7, 13): Fable paired retention (33/49 observable, 33/53, 30/50) and no-source majority (12/13)."""
import json, re, sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
import bench_items as B

items_by_id = {k: B.load(k) for k in B.ITEMS}
prompts = {(r["item"], r["version"], r["kind"], r["task"]): r["prompt"] for r in
           (json.loads(l) for l in (ROOT / "bench/essence/prompts.jsonl").read_text().splitlines() if l.strip())}
ess_rows = [json.loads(l) for l in (ROOT / "bench/claude-fable/results-essence.jsonl").read_text().splitlines() if l.strip()]

def true_letter(item, prompt):
    proto = items_by_id[item].get("proto")
    if not proto:
        return "F"
    for m in re.finditer(r"^([A-E])\.\s*(.+)$", prompt, re.M):
        if m.group(2).strip() == proto.strip():
            return m.group(1)
    raise ValueError(item)

def parse_l3_first(txt):
    m = re.match(r"^(?:\*\*|#+\s*)?([A-F])(?:\b|[.):])", (txt or "").strip())
    return m.group(1) if m else None

def parse_l3_fallback(txt):
    c = parse_l3_first(txt)
    if c:
        return c
    ms = re.findall(r"\b([A-F])\b", txt or "")
    return ms[-1] if ms else None

by_item_kind = defaultdict(list)
for r in ess_rows:
    if r["task"] == "L3" and r["version"] == "BN" and r["kind"] in ("orig", "scrambled"):
        by_item_kind[(r["item"], r["kind"])].append(r)

named_bn = sorted(k for k, it in items_by_id.items() if it.get("proto") and B.has_b(k))
nosource_bn = sorted(k for k, it in items_by_id.items() if not it.get("proto") and B.has_b(k))

orig_wins_avail, scr_wins_avail, scr_has_ans = set(), set(), set()
orig_wins_2of3, scr_wins_2of3 = set(), set()

for it in named_bn:
    corr = true_letter(it, prompts[(it, "BN", "orig", "L3")])
    for kind, win_av, win_23 in (("orig", orig_wins_avail, orig_wins_2of3), ("scrambled", scr_wins_avail, scr_wins_2of3)):
        ans = [r for r in by_item_kind[(it, kind)] if not r.get("refused")]
        if kind == "scrambled" and len(ans) > 0:
            scr_has_ans.add(it)
        hits = sum(1 for r in ans if parse_l3_first(r.get("text")) == corr)
        if len(ans) > 0 and hits > len(ans) / 2:
            win_av.add(it)
        if hits >= 2:
            win_23.add(it)

no_scr = sorted(orig_wins_avail - scr_has_ans)
obs = orig_wins_avail & scr_has_ans
print(f"Fable available-vote orig wins: {len(orig_wins_avail)}")
print(f"  of which no scrambled answer: {len(no_scr)} -> {no_scr}")
print(f"  retained / observable pairs:  {len(obs & scr_wins_avail)}/{len(obs)}")
print(f"  retained / all orig wins:     {len(orig_wins_avail & scr_wins_avail)}/{len(orig_wins_avail)}")
print(f"Fable >=2/3 on each version:    {len(orig_wins_2of3 & scr_wins_2of3)}/{len(orig_wins_2of3)}")

ns_maj = 0
ns_obs = 0
for it in nosource_bn:
    ans = [r for r in by_item_kind[(it, "orig")] if not r.get("refused")]
    if ans:
        ns_obs += 1
        picks = sum(1 for r in ans if parse_l3_fallback(r.get("text")) in ("A", "B", "C", "D", "E"))
        if picks > len(ans) / 2:
            ns_maj += 1
print(f"Fable no-source BN original available majority picking A-E: {ns_maj}/{ns_obs}")
