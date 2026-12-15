"""Recognition rates under three readings (post hoc, 2026-12-15). Read-only.

  planned   the pre-registered score (S: judge name matches the source or class pattern; L0-L2: the patterns over the
            answer, after a leading Yes for L1 / L2)
  source    the strict grader says the answer names the source itself or its own setting (main or passing)
  strict    source, put forward as the answer's main account

Rate = mean over items of the per-item mean over draws; answers the strict grader did not see count as none.
Business-wording cells are also given without the items GPT's blind reading put in group A (source-domain words left
in the business nodes), and without the items either reader put there.
  python bench/recog-strict/strict_rates.py   -> bench/recog-strict/strict_rates.json
"""
import glob, json, re, sys, unicodedata
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import bench_analyze as A  # noqa: E402
import bench_essence as E  # noqa: E402
import bench_items as B  # noqa: E402

HERE = ROOT / "bench" / "recog-strict"
TAGS = ROOT / "bench" / "recog-node-check"
st = {x["id"]: x["res"] for x in map(json.loads, open(HERE / "strict-deepseek-chat.jsonl"))}
gptA = {x["item"] for x in map(json.loads, open(TAGS / "gpt-blind" / "tags.jsonl")) if x["group"] == "A"}
myA = set(json.load(open(TAGS / "node_tags.json"))["A"])

FRONT = ["gemini-4-carbon", "gemini-4-neon", "qwen4-max"]
LARGE = ["qwen3.8-27b", "qwen3.6-27b", "qwen3.6-35b-a3b", "qwen3.5-27b", "qwen3.5-35b-a3b", "gemma-4-31b-it", "gemma-4-26b-a4b-it"]


def norm(s):
    s = unicodedata.normalize("NFKC", s or "").lower()
    s = re.sub(r"[‐-―−]", "-", s)
    return re.sub(r"[\s*_`]+", " ", s).strip()


# (cell, subject, item) -> {"planned": [...], "source": [...], "strict": [...]}
D = defaultdict(lambda: defaultdict(list))
quote_ok, quote_n = 0, 0
res, v, ex, jd, cell, recog = A.build("deepseek-chat")
for k, r in res.items():
    s, i, ver, kind, task, rep = k
    if task != "S" or not B.has_p(i):
        continue
    jid = "|".join(map(str, k))
    j = jd.get(jid + "|recog")
    if j is None:
        continue
    d = B.load(i)
    nm = j.get("names") or ""
    planned = bool(j.get("identifies")) and bool(re.search(d["proto_re"], nm, re.I) or re.search(d["class_re"], nm, re.I))
    x = st.get("S|" + jid) or {}
    src = x.get("level") == "source"
    strict = src and x.get("role") == "main"
    if strict:
        quote_n += 1
        quote_ok += norm(x.get("quote"))[:60] in norm(r.get("text"))
    c = D[(f"S {ver} {kind}", s, i)]
    c["planned"].append(int(planned)); c["source"].append(int(src)); c["strict"].append(int(strict))
for r in E.load_rows(sorted(glob.glob(str(ROOT / "bench/essence/results*.jsonl")))):
    i, t = r["item"], r["task"]
    if t not in ("L0", "L1", "L2") or not E._proto(i):
        continue
    sc = E.score(r)
    if sc.get("label") == "unparsed":
        continue
    planned = bool(sc.get("family") or sc.get("class"))
    jid = "E|" + "|".join(map(str, (r["subject"], i, r["version"], r["kind"], t, r["rep"])))
    x = st.get(jid) or {}
    src = x.get("level") == "source"
    strict = src and x.get("role") == "main"
    if strict:
        quote_n += 1
        quote_ok += norm(x.get("quote"))[:60] in norm(r.get("text"))
    c = D[(f"{t} {r['version']} {r['kind']}", r["subject"], i)]
    c["planned"].append(int(planned)); c["source"].append(int(src)); c["strict"].append(int(strict))

cells = sorted({c for c, _, _ in D})
subjects = sorted({s for _, s, _ in D}, key=lambda s: (s not in FRONT, s not in LARGE, FRONT.index(s) if s in FRONT else 0, s))
out = {"quote_found": [quote_ok, quote_n], "rates": {}}


def rate(c, s, items, m):
    per = [sum(D[(c, s, i)][m]) / len(D[(c, s, i)][m]) for i in items if D[(c, s, i)][m]]
    return (round(100 * sum(per) / len(per), 1), len(per)) if per else (None, 0)


for c in cells:
    items_all = sorted({i for cc, _, i in D if cc == c})
    subsets = {"all": items_all}
    if " BN " in f" {c} ":
        subsets["not gpt A"] = [i for i in items_all if i not in gptA]
        subsets["neither A"] = [i for i in items_all if i not in gptA and i not in myA]
    for name, items in subsets.items():
        for s in subjects:
            for m in ("planned", "source", "strict"):
                out["rates"][f"{c}|{name}|{s}|{m}"] = rate(c, s, items, m)
json.dump(out, open(HERE / "strict_rates.json", "w"), indent=0)

print("strict hits whose quote is found in the answer:", out["quote_found"])
short = {"gemini-4-carbon": "Carbon", "gemini-4-neon": "Neon", "qwen4-max": "Qwen4Max"}
for c in cells:
    for name in ("all", "not gpt A", "neither A"):
        keys = [k for k in out["rates"] if k.startswith(f"{c}|{name}|")]
        if not keys:
            continue
        n_items = max(out["rates"][k][1] for k in keys)
        line = f"{c:18s} {name:10s} n={n_items:2d} |"
        for m in ("planned", "source", "strict"):
            f = [out["rates"][f"{c}|{name}|{s}|{m}"][0] for s in FRONT]
            lg = [out["rates"][f"{c}|{name}|{s}|{m}"][0] for s in LARGE]
            sm = [out["rates"][f"{c}|{name}|{s}|{m}"][0] for s in subjects if s not in FRONT and s not in LARGE]
            lg, sm = [x for x in lg if x is not None], [x for x in sm if x is not None]
            line += f" {m}: " + "/".join("-" if x is None else f"{x:.0f}" for x in f)
            line += f" L{min(lg):.0f}-{max(lg):.0f}" if lg else ""
            line += f" s{min(sm):.0f}-{max(sm):.0f} |" if sm else " |"
        print(line)
