"""My own counts, kept apart from GPT's script: alarms by my own parse of the last 'Sequence:' line,
same-prompt disagreements, and a random sample of alarm answers (my seed) with excerpts for blind labelling."""
import glob, sys, re, json, random, collections
S, OUT = sys.argv[1], sys.argv[2]
sys.path.insert(0, S); sys.dont_write_bytecode = True
import bench_essence as E
LARGE = ["qwen3.8-27b", "qwen3.6-27b", "qwen3.5-27b", "qwen3.6-35b-a3b", "qwen3.5-35b-a3b", "gemma-4-31b-it", "gemma-4-26b-a4b-it"]
def my_alarm(text):
    lines = [l for l in (text or "").splitlines() if l.strip().lower().lstrip("*# ").startswith("sequence:")]
    if not lines: return None
    tail = lines[-1].split(":", 1)[1]
    return bool(re.findall(r"\d+", tail))
last = {}
for folder in ("data", "data2"):
    for r in E.load_rows(sorted(glob.glob(f"{S}/bench/essence/{folder}/*.jsonl"))):
        if r["task"] != "W" or r["kind"] not in ("dangling", "patched") or not r.get("ok", True): continue
        k = (r["subject"], r["version"], r["kind"], r["item"], r.get("rep", 0))
        if k not in last or str(r.get("ts", "")) >= str(last[k].get("ts", "")): last[k] = r
rows = list(last.values())
agree = sum((my_alarm(r.get("text")) is True) == bool(E.score(r).get("verdict")) for r in rows)
print(f"rows (last ok draw per subject/cell/rep): {len(rows)}; my parse agrees with score() on {agree}")
cnt = collections.Counter(); tot = collections.Counter(); byp = collections.defaultdict(list)
for r in rows:
    a = bool(E.score(r).get("verdict")); k = (r["subject"], r["version"], r["kind"])
    tot[k] += 1; cnt[k] += a; byp[k + (r["item"],)].append(a)
stats = {}
print(f"{'subject':34s} " + " ".join(f"{v}-{kd[:4]:4s}" for v in ("BN", "PN", "N", "BS", "BX") for kd in ("dangling",)) + " | BN-patched | prompts with mixed draws (BN dangling / all dangling)")
for s in sorted({k[0] for k in tot}):
    cells = [f"{cnt[(s, v, 'dangling')]:4d}/{tot[(s, v, 'dangling')]:<4d}" if tot[(s, v, "dangling")] else "    -    " for v in ("BN", "PN", "N", "BS", "BX")]
    mixed_bn = sum(1 for k, v in byp.items() if k[0] == s and k[1] == "BN" and k[2] == "dangling" and len(v) >= 2 and 0 < sum(v) < len(v))
    mixed_all = sum(1 for k, v in byp.items() if k[0] == s and k[2] == "dangling" and len(v) >= 2 and 0 < sum(v) < len(v))
    npr = sum(1 for k, v in byp.items() if k[0] == s and k[2] == "dangling" and len(v) >= 2)
    stats[s] = dict(alarms={f"{v}/{kd}": [cnt[(s, v, kd)], tot[(s, v, kd)]] for v in ("BN", "PN", "N", "BS", "BX") for kd in ("dangling", "patched") if tot[(s, v, kd)]}, mixed_bn=mixed_bn, mixed_all=mixed_all, prompts=npr)
    print(f"{s[:34]:34s} " + " ".join(cells) + f" | {cnt[(s, 'BN', 'patched')]:3d}/{tot[(s, 'BN', 'patched')]:<3d} | {mixed_bn:3d} / {mixed_all:3d} of {npr}")
print("seven open 26-35B, BN dangling alarms:", sum(cnt[(s, "BN", "dangling")] for s in LARGE), "of", sum(tot[(s, "BN", "dangling")] for s in LARGE))
json.dump(stats, open(f"{OUT}/my-stats.json", "w"), indent=1, sort_keys=True)
# blind sample
rng = random.Random("claude-locus-20261214")
picks = []
for s in LARGE + ["granite-4.2-8b", "phi-4", "llama-3.1-8b"]:
    pool = sorted((r for r in rows if r["subject"] == s and r["version"] == "BN" and r["kind"] == "dangling" and E.score(r).get("verdict")), key=lambda r: (r["item"], r.get("rep", 0)))
    picks += rng.sample(pool, min(3 if s in LARGE else 1, len(pool)))
MARK = re.compile(r"assum|implicit|presum|no rule|not listed|not explicitly|missing|cannot reach|can't reach|unreachable|not reachable|no way to|never reach|no transition|starting state|initial state|starts in|start state|however|wait", re.I)
with open(f"{OUT}/my-sample.md", "w", encoding="utf-8") as f:
    for n, r in enumerate(picks, 1):
        full = ((r.get("reasoning") or "").strip() + "\n\n" if (r.get("reasoning") or "").strip() else "") + (r.get("text") or "")
        st = E.structure(r["item"], "dangling"); seq = re.findall(r"\d+", [l for l in (r.get("text") or "").splitlines() if "equence:" in l][-1].split(":", 1)[1])
        words = full.split()
        sents = re.split(r"(?<=[.!?])\s+|\n+", full)
        hits = [s.strip() for s in sents if MARK.search(s) and 4 < len(s.split()) < 90]
        f.write(f"\n## {n}. {r['subject']} | {r['item']} | rep {r.get('rep', 0)} | {len(words)} words | reasoning field: {'yes' if (r.get('reasoning') or '').strip() else 'no'} | final sequence: {','.join(seq)}\n")
        pr = E.prompt(r["item"], "BN", "W", "dangling")
        start = re.search(r'It starts in "([^"]+)"', pr); f.write(f"start state: {start.group(1) if start else '?'}\n")
        for q in seq[:3]:
            m = re.search(rf"^{q}\. (.+)$", pr, re.M); f.write(f"rule {q}: {m.group(1)[:170] if m else '?'}\n")
        srcs = set(re.findall(r'When in "([^"]+)"', pr)); into = set(re.findall(r'(?:moves to|stays in) "([^"]+)"', pr))
        f.write("FIRST 110 WORDS: " + " ".join(words[:110]) + "\n")
        f.write("MARKED SENTENCES (first 9): " + " || ".join(hits[:9])[:1500] + "\n")
        f.write("LAST 90 WORDS: " + " ".join(words[-90:]) + "\n")
print("sample written:", len(picks), "answers")
