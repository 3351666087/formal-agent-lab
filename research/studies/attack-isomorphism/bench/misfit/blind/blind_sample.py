"""Stratified sample of misfit grades for a blind second reader (GPT via Codex), 2026-12-15.

Strata follow the claims the misfit result carries: Gemini notices scrambling; Fable and Qwen 4 Max notice and still
name or choose the source; open models notice less; originals and patched rules are almost never called misfits.
Run where the essence answers are (router): python bench/misfit/blind/blind_sample.py
Writes items.md (what the reader sees: rules, question, answer) and key.json (stratum and DeepSeek's grade).
"""
import json, random, sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent))
import misfit_judge as M  # noqa: E402

E = M.E
GEM = {"gemini-4-carbon", "gemini-4-neon"}
FAB, QWM = "claude-fable-5.2", "qwen4-max"
PLAN = [("gemini scrambled yes", 10), ("fable scrambled yes, source", 12), ("fable scrambled yes, no source", 6),
        ("fable scrambled no", 5), ("qwen4max scrambled yes, source", 8), ("qwen4max scrambled yes, no source", 4),
        ("qwen4max scrambled no", 10), ("open scrambled yes", 8), ("open scrambled no", 8),
        ("orig/patched yes", 6), ("orig/patched no", 6)]


def stratum(r, m):
    sc = E.score(r)
    src = bool(sc.get("correct_late")) if r["task"] == "L3" else sc.get("label") == "yes"
    s, yes = r["subject"], "yes" if m else "no"
    if r["kind"] != "scrambled":
        return f"orig/patched {yes}"
    if s in GEM:
        return f"gemini scrambled {yes}"
    who = "fable" if s == FAB else "qwen4max" if s == QWM else "open"
    if who == "open" or not m:
        return f"{who} scrambled {yes}"
    return f"{who} scrambled yes, {'source' if src else 'no source'}"


def main():
    g = {x["id"]: x["res"] for x in map(json.loads, open(M.OUT))}
    pools = {}
    for r in M.all_rows():
        x = g.get(M.rid(r))
        if x is None:
            continue
        pools.setdefault(stratum(r, x.get("misfit") == "yes"), []).append((r, x))
    rnd = random.Random(20261215)
    picked = []
    for name, n in PLAN:
        pool = sorted(pools.get(name, []), key=lambda t: M.rid(t[0]))
        picked += [(name, r, x) for r, x in rnd.sample(pool, min(n, len(pool)))]
    rnd.shuffle(picked)
    key, md = {}, ["# Answers to grade\n"]
    for i, (name, r, x) in enumerate(picked, 1):
        aid = f"M{i:03d}"
        key[aid] = {"rid": M.rid(r), "stratum": name, "deepseek": x.get("misfit"), "quote": x.get("quote", "")}
        p = E.prompt(r["item"], r["version"], r["task"], r["kind"])
        md += [f"## {aid}\n", "### User message\n", p.strip(), "\n### Answer\n", r["text"].strip(), "\n"]
    (HERE / "items.md").write_text("\n".join(md))
    json.dump(key, open(HERE / "key.json", "w"), indent=1)
    print(len(key), "answers;", {n: sum(1 for v in key.values() if v["stratum"] == n) for n, _ in PLAN})


if __name__ == "__main__":
    main()
