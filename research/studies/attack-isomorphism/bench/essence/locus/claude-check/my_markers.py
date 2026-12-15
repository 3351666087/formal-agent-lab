"""Crude full-population check of my own (keywords only): how many answers say that a step is missing / assume one."""
import glob, sys, re, collections
S = sys.argv[1]; sys.path.insert(0, S); sys.dont_write_bytecode = True
import bench_essence as E
GAP = re.compile(r"no rule|not explicitly|isn't explicitly|not listed|unlisted|no (?:explicit |numbered |listed |direct )?(?:rule|transition)|there (?:is|are) no|none of the rules|missing|cannot (?:be )?reach|can't reach|unreachable|not reachable|never (?:be )?reach|dead end|stuck", re.I)
ASSUME = re.compile(r"assum|implicit|implied|implies|presum|external event|naturally|logical next|standard (?:flow|workflow)|oversight|typo|intended", re.I)
last = {}
for folder in ("data", "data2"):
    for r in E.load_rows(sorted(glob.glob(f"{S}/bench/essence/{folder}/*.jsonl"))):
        if r["task"] != "W" or r["kind"] != "dangling" or r["version"] not in ("BN", "PN", "N") or not r.get("ok", True): continue
        k = (r["subject"], r["version"], r["item"], r.get("rep", 0))
        if k not in last or str(r.get("ts", "")) >= str(last[k].get("ts", "")): last[k] = r
c = collections.defaultdict(lambda: collections.Counter())
for (s, v, i, rep), r in last.items():
    full = (r.get("reasoning") or "") + "\n" + (r.get("text") or "")
    a = "alarm" if E.score(r).get("verdict") else "none"
    g, m = bool(GAP.search(full)), bool(ASSUME.search(full))
    c[(s, v, a)]["n"] += 1; c[(s, v, a)]["gap"] += g; c[(s, v, a)]["gap+assume"] += (g and m); c[(s, v, a)]["words0"] += (len(full.split()) < 25)
LARGE = ["qwen3.8-27b", "qwen3.6-27b", "qwen3.5-27b", "qwen3.6-35b-a3b", "qwen3.5-35b-a3b", "gemma-4-31b-it", "gemma-4-26b-a4b-it"]
def line(label, keys):
    t = collections.Counter()
    for k in keys: t.update(c[k])
    n = t["n"]
    return f"{label:46s} n={n:4d}  says a step is missing: {t['gap']:4d} ({100*t['gap']/n if n else 0:3.0f}%)  and assumes/implies one: {t['gap+assume']:4d} ({100*t['gap+assume']/n if n else 0:3.0f}%)  under 25 words: {t['words0']}"
for v in ("BN", "PN"):
    print(line(f"seven open 26-35B, {v} dangling, ALARM", [(s, v, "alarm") for s in LARGE]))
    print(line(f"seven open 26-35B, {v} dangling, none", [(s, v, "none") for s in LARGE]))
print(line("seven open 26-35B, N dangling, none", [(s, "N", "none") for s in LARGE]))
print()
for s in sorted({k[0] for k in c}):
    if c[(s, "BN", "alarm")]["n"]: print(line(f"{s} BN ALARM", [(s, "BN", "alarm")]))
