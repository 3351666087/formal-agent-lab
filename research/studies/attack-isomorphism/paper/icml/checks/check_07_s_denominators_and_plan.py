#!/usr/bin/env python3
"""Check 07 (Review items 12, 14, 15, 16, 19, 22, 24, 25, 26, 28, 29): S denominators, cut-offs, H patch, W counts, thinking switch."""
import json, re, sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
import bench_items as B

# 1. S unique prompts in bench/prompts.jsonl (item 12)
s_rows = [json.loads(l) for l in (ROOT / "bench/prompts.jsonl").read_text().splitlines() if l.strip() and json.loads(l).get("task") == "S"]
s_n_orig = [r for r in s_rows if r["version"] == "N" and r["kind"] == "orig"]
s_n_scr = [r for r in s_rows if r["version"] == "N" and r["kind"] == "scrambled"]
named_items = {k for k in B.ITEMS if B.load(k).get("proto")}
print(f"S N orig: {len(s_n_orig)} items, {len({r['prompt'] for r in s_n_orig})} unique prompts")
s_n_orig_named = [r for r in s_n_orig if r["item"] in named_items]
print(f"S N orig (named): {len(s_n_orig_named)} items, {len({r['prompt'] for r in s_n_orig_named})} unique prompts")
print(f"S N scrambled: {len(s_n_scr)} items, {len({r['prompt'] for r in s_n_scr})} unique prompts")

# 2. analysis.json vs paper-stats.json for S (item 12)
an = json.loads((ROOT / "paper/data/analysis.json").read_text())
ps = json.loads((ROOT / "paper/data/paper-stats.json").read_text())
for m in ("gemini-4-carbon", "gemini-4-neon"):
    print(f"analysis[{m}] recognition: {an['models'][m]['recognition']}")
    print(f"paper-stats recog[{m}]:    {ps['recog']['models'][m]}")
print(f"judge_agreement: {an['judge_agreement']}")

# 3. W prompt counts by (version, kind) (item 26)
ep = [json.loads(l) for l in (ROOT / "bench/essence/prompts.jsonl").read_text().splitlines() if l.strip()]
wc = Counter((r["version"], r["kind"]) for r in ep if r["task"] == "W")
print(f"\nW prompt counts by (version, kind): {dict(sorted(wc.items()))}")

# 4. Qwen 3.6 27B answer accuracy on N original W (item 16) and unflagged PN count (item 26)
estats = json.loads((ROOT / "paper/data/essence-stats.json").read_text())
q36 = estats["models"]["qwen3.6-27b"]
print(f"qwen3.6-27b N|orig W: majority={q36['E1']['N|orig']['right']['est']}, answers={q36['E1']['N|orig']['answers']['est']}")
print(f"qwen3.6-27b E2 PN gap n={q36['E2']['PN']['gap_dangling_minus_patched']['n']}, unflagged n={q36['E2']['PN']['gap_unflagged']['n']}")

# 5. H_ns_lowe patch state/rule counts (item 24)
for r in ep:
    if r["item"] == "H_ns_lowe" and r["version"] == "BN" and r["task"] == "W" and r["kind"] in ("orig", "patched"):
        m_st = re.search(r"It has these states:\s*(.+?)\.\s*It starts", r["prompt"])
        st = re.findall(r'"([^"]+)"', m_st.group(1))
        ru = re.findall(r'\n\d+\.\s*When in ', r["prompt"])
        print(f"H_ns_lowe BN {r['kind']}: {len(st)} states, {len(ru)} rules")

# 6. Human validation completeness (item 19)
hv = json.loads((ROOT / "paper/data/human-validation.json").read_text())
print(f"\nhuman-validation completeness: {hv['completeness']}")

# 7. Supplement 3/4 posthoc & BN' cut-off sequences (items 15, 25)
s3p = json.loads((ROOT / "paper/data/supplement3-posthoc.json").read_text())
print(f"s3 phrase pattern: {s3p['pattern']}")
print(f"s3 BC phrase screen (with seq): {s3p['answers that repeat words of the sentence, BC dangling']['with a sequence']}")
s4 = json.loads((ROOT / "paper/data/supplement4-stats.json").read_text())
tot_cut = sum(v["cut off, BN' dangling"][0] for v in s4["models"].values())
tot_cut_seq = sum(v["cut off, BN' dangling"][1] for v in s4["models"].values())
print(f"s4 BN' dangling cutoffs with parsed sequence: {tot_cut_seq}/{tot_cut}")

# 8. Thinking switch counts (136 collected per round -> 2,720 vs 134 matched -> 2,680) (item 22)
s2 = json.loads((ROOT / "paper/data/supplement2-stats.json").read_text())
rounds_sum = sum(len(v["rounds"]) for v in s2["T"]["models"].values())
print(f"\nThinking switch complete rounds: {rounds_sum} (x136={rounds_sum*136}, x134={rounds_sum*134})")

# 9. New drafts: 47 attack/weakness (N01..N47) + 10 synthetic controls (C01..C10) (item 29)
n_new = [k for k in B.ITEMS if re.match(r"^N\d+_", k)]
c_new = [k for k in B.ITEMS if re.match(r"^C\d+_", k)]
print(f"New drafts: {len(n_new)+len(c_new)} total ({len(n_new)} N01-N47 attack/weakness + {len(c_new)} C01-C10 controls)")
