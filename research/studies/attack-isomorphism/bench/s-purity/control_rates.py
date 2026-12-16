"""Words-versus-wiring analysis of open naming (task S), 2026-12-15.

Strict naming = the DeepSeek strict grader says the answer names the item's documented source (or its specific technical
setting) as its main account. Answers that match neither the item's source nor class pattern were not sent to the strict
grader and count as misses. Refused or empty answers are dropped (rate over answered draws); per-item rate = mean over
answered draws, model rate = mean over items with at least one answered draw.

Cells: business wording original (words + wiring), business scrambled (same words and sentences, destinations scrambled),
numbered original (wiring, no words), numbered scrambled (neither), protocol original.
Item tiers: all 56 named-source items; 45 not flagged by the blind item reader (GPT group A); 41 flagged by neither
reader; and the items the second blind item audit judged nameable from words alone "no".

Writes control_rates.json and prints the tables.
  uv run --frozen python bench/s-purity/control_rates.py
"""
import json, random, sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import bench_analyze as A  # noqa: E402
import bench_essence as E  # noqa: E402

HERE = Path(__file__).resolve().parent
FAB = ROOT / "bench" / "claude-fable"
MODELS = ["gemini-4-carbon", "gemini-4-neon", "claude-fable-5.2", "claude-opus-5.5", "qwen4-max"]
CELLS = [("BN", "orig"), ("BN", "scrambled"), ("N", "orig"), ("N", "scrambled"), ("PN", "orig")]
to_d = lambda x: x if isinstance(x, dict) else eval(x)  # noqa: E731


def jl(p):
    return [json.loads(l) for l in open(p)] if Path(p).exists() else []


def main():
    named = sorted(x["item"] for x in jl(ROOT / "bench/recog-node-check/gpt-blind/tags.jsonl"))
    gpt_a = {x["item"] for x in jl(ROOT / "bench/recog-node-check/gpt-blind/tags.jsonl") if x.get("group") == "A"}
    my_a = set(json.load(open(ROOT / "bench/recog-node-check/node_tags.json"))["A"])
    cues = {x["item"]: x["words_alone"] for x in jl(HERE / "gpt/item-cues.jsonl")}
    tiers = {"all56": named, "nonA45": [i for i in named if i not in gpt_a],
             "neitherA41": [i for i in named if i not in gpt_a | my_a]}
    if cues:
        tiers["words_alone_no"] = [i for i in named if cues.get(i) == "no"]
        tiers["words_alone_yes_maybe"] = [i for i in named if cues.get(i) in ("yes", "maybe")]

    st = {}
    for p in [ROOT / "bench/recog-strict/strict-deepseek-chat.jsonl", FAB / "strict-deepseek-chat.jsonl",
              HERE / "strict-deepseek-chat.jsonl"]:
        st.update({x["id"]: to_d(x["res"]) for x in jl(p)})
    hit = lambda k: (lambda g: g.get("level") == "source" and g.get("role") == "main")(st.get(k) or {})  # noqa: E731

    draws = defaultdict(list)  # (model, ver, kind, item) -> [0/1]
    res = A.build("deepseek-chat")[0]
    for k, r in res.items():
        s, i, ver, kind, task, rep = k
        if task == "S" and s in MODELS and i in named and (ver, kind) in CELLS and (r.get("text") or "").strip():
            draws[(s, ver, kind, i)].append(hit("S|" + "|".join(map(str, k))))
    for r in jl(FAB / "results-main.jsonl"):
        if r["task"] == "S" and r["item"] in named and (r["version"], r["kind"]) in CELLS:
            if r.get("refused") or not r.get("ok") or not (r.get("text") or "").strip():
                continue
            k = "|".join(map(str, (r["subject"], r["item"], r["version"], r["kind"], "S", r["rep"])))
            draws[(r["subject"], r["version"], r["kind"], r["item"])].append(hit("S|" + k))
    for p in [HERE / "results-claude.jsonl", HERE / "results-others.jsonl"]:
        for r in jl(p):
            if not r.get("ok") or r.get("refused") or not (r.get("text") or "").strip():
                continue
            k = "|".join(map(str, (r["subject"], r["item"], r["version"], r["kind"], "S", r["rep"])))
            draws[(r["subject"], r["version"], r["kind"], r["item"])].append(hit("S|" + k))

    item_rate = {k: sum(v) / len(v) for k, v in draws.items() if v}
    n_draws = {k: len(v) for k, v in draws.items()}

    def rate(m, ver, kind, items):
        xs = [item_rate[(m, ver, kind, i)] for i in items if (m, ver, kind, i) in item_rate]
        return (100 * sum(xs) / len(xs), len(xs)) if xs else (None, 0)

    def paired(m, a, b, items, B=4000, seed=7):
        """item-paired difference a - b (percentage points) with an item bootstrap 95% interval"""
        its = [i for i in items if (m, *a, i) in item_rate and (m, *b, i) in item_rate]
        if not its:
            return None
        d = [item_rate[(m, *a, i)] - item_rate[(m, *b, i)] for i in its]
        rng = random.Random(seed)
        bs = sorted(sum(rng.choice(d) for _ in d) / len(d) for _ in range(B))
        return dict(n=len(its), diff=round(100 * sum(d) / len(d), 1),
                    ci=[round(100 * bs[int(.025 * B)], 1), round(100 * bs[int(.975 * B) - 1], 1)])

    out = {"tiers": {t: len(v) for t, v in tiers.items()}, "rates": {}, "paired": {}, "items": {}}
    for t, items in tiers.items():
        print(f"\n== {t} ({len(items)} items): strict S naming, item mean % (items with an answer)")
        print(f"{'model':18s}" + "".join(f"{v + ' ' + k[:4]:>14s}" for v, k in CELLS))
        for m in MODELS:
            row = []
            for v, k in CELLS:
                r, n = rate(m, v, k, items)
                out["rates"][f"{t}|{m}|{v}|{k}"] = [None if r is None else round(r, 1), n]
                row.append("--" if r is None else f"{r:.1f} ({n})")
            print(f"{m:18s}" + "".join(f"{x:>14s}" for x in row))
        for m in MODELS:
            for name, a, b in [("BNorig-BNscr", ("BN", "orig"), ("BN", "scrambled")),
                               ("Norig-Nscr", ("N", "orig"), ("N", "scrambled"))]:
                p = paired(m, a, b, items)
                if p:
                    out["paired"][f"{t}|{m}|{name}"] = p
                    print(f"  {m:18s} {name}: {p['diff']:+.1f} pp [{p['ci'][0]}, {p['ci'][1]}] on {p['n']} items")

    # item-level table: which items keep the name when the wiring is scrambled
    for i in named:
        out["items"][i] = {m: {f"{v}|{k}": (round(item_rate[(m, v, k, i)], 2), n_draws[(m, v, k, i)])
                               for v, k in CELLS if (m, v, k, i) in item_rate} for m in MODELS}
        out["items"][i]["_tier"] = ("gptA" if i in gpt_a else "myA" if i in my_a else "clean") + \
            (f"|cue:{cues.get(i)}" if cues else "")
        out["items"][i]["_reach_scr"] = bool(E.reachable(i, "scrambled")) if hasattr(E, "reachable") else None
    print("\nitems named (>=1/3 draws) on BN scrambled, by model:")
    for m in MODELS:
        keep = [i for i in named if item_rate.get((m, "BN", "scrambled", i), 0) > 0]
        print(f"  {m}: {len(keep)}  " + " ".join(f"{i.split('_')[0]}{'*' if i in gpt_a | my_a else ''}" for i in keep))
    json.dump(out, open(HERE / "control_rates.json", "w"), indent=1)


if __name__ == "__main__":
    main()
