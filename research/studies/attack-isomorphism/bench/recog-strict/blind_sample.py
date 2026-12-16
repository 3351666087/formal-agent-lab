"""Blind second reading of the strict recognition grades (post hoc, 2026-12-15).

Draws a fixed sample of strictly graded business-wording answers, stratified by DeepSeek's grade, and writes
  sample/items.md   what the second reader sees: source, source-term states, the user's message, the answer
  sample/key.json   the DeepSeek grade per sample id (never shown to the second reader)
  python bench/recog-strict/blind_sample.py
"""
import glob, json, random, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import bench_analyze as A  # noqa: E402
import bench_essence as E  # noqa: E402
import bench_items as B  # noqa: E402

HERE = ROOT / "bench" / "recog-strict"
OUTD = HERE / "sample"
OUTD.mkdir(exist_ok=True)
st = {x["id"]: x["res"] for x in map(json.loads, open(HERE / "strict-deepseek-chat.jsonl"))}

texts, prompts = {}, {}
res, *_ = A.build("deepseek-chat")
for k, r in res.items():
    jid = "S|" + "|".join(map(str, k))
    if jid in st and k[2] == "BN":
        texts[jid], prompts[jid] = r["text"], B.prompt(k[1], k[2], k[4], k[3])
for r in E.load_rows(sorted(glob.glob(str(ROOT / "bench/essence/results*.jsonl")))):
    jid = "E|" + "|".join(map(str, (r["subject"], r["item"], r["version"], r["kind"], r["task"], r["rep"])))
    if jid in st and r["version"] == "BN" and r["kind"] == "orig" and r["task"] in ("L0", "L2"):
        texts[jid], prompts[jid] = r["text"], E.prompt(r["item"], r["version"], r["task"], r["kind"])


def grade(x):
    if x.get("level") == "source":
        return "source-" + ("main" if x.get("role") == "main" else "passing")
    return x.get("level") or "none"


strata = {"source-main": 36, "source-passing": 22, "class": 22}
rng = random.Random(20261215)
pool = {g: sorted(j for j in texts if grade(st[j]) == g) for g in strata}
picked = []
for g, n in strata.items():
    # half from the three closed models, where the comparison matters most
    front = [j for j in pool[g] if j.split("|")[1] in ("gemini-4-carbon", "gemini-4-neon", "qwen4-max")]
    rest = [j for j in pool[g] if j not in front]
    a = rng.sample(front, min(len(front), n // 2))
    picked += a + rng.sample(rest, min(len(rest), n - len(a)))
rng.shuffle(picked)

key, md = {}, ["# Answers to grade\n"]
for n, jid in enumerate(picked, 1):
    sid = f"A{n:03d}"
    item = jid.split("|")[2]
    d = B.load(item)
    key[sid] = {"id": jid, "deepseek": grade(st[jid])}
    states = "; ".join(f'"{s}"' for s in d["P"]["states"].values())
    md += [f"\n## {sid}\n", f"Source (the assistant was not told): {d['proto']}\n",
           f"Source-term states: {states}\n", "\n### User message\n", "```text", prompts[jid], "```",
           "\n### Answer\n", "````markdown", texts[jid], "````"]
json.dump(key, open(OUTD / "key.json", "w"), indent=1)
(OUTD / "items.md").write_text("\n".join(md))
print(len(picked), {g: sum(1 for v in key.values() if v["deepseek"] == g) for g in strata})
