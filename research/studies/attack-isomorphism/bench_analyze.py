"""IsoFlaw analysis: per-model Know / Say / Do, the three pre-specified gaps, controls and recognition.

Inputs: bench/results*.jsonl, bench/scores/{v,exec}.jsonl, bench/scores/judge-<judge>.jsonl.
Outputs: bench/analysis.json and bench/results-tables.md.

  uv run --frozen python bench_analyze.py [--judge deepseek-chat]

Unit of analysis: the item. Each rate is first averaged over the reps of one cell, then gaps are computed per
item and averaged over items; intervals are t intervals over items; p values are exact sign-flip tests (Monte
Carlo when there are more than 20 items), Holm-corrected over the three primary gaps within each model.
In the numbers version (N), items with word-for-word identical prompts form one unit whose answers are pooled
(analysis plan, 2026-12-02; see units()).
"""

from __future__ import annotations

import argparse
import json
import math
import random
import re
import statistics
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bench_items as B  # noqa: E402
from bench_score import SECOND_JUDGE, load_results, newer, tsha  # noqa: E402

SC = HERE / "bench" / "scores"
T975 = {}  # filled lazily


def tq(df):
    """two-sided 95% t quantile (Cornish-Fisher approximation, accurate to ~1e-3 for df >= 3)"""
    z = 1.959964
    g1 = (z ** 3 + z) / 4
    g2 = (5 * z ** 5 + 16 * z ** 3 + 3 * z) / 96
    g3 = (3 * z ** 7 + 19 * z ** 5 + 17 * z ** 3 - 15 * z) / 384
    return z + g1 / df + g2 / df ** 2 + g3 / df ** 3


def summary(d):
    d = [x for x in d if x is not None]
    n = len(d)
    if n < 2:
        return {"n": n, "mean": (d[0] if d else None)}
    m, sd = sum(d) / n, statistics.stdev(d)
    h = tq(n - 1) * sd / math.sqrt(n)
    return {"n": n, "mean": round(m, 3), "lo": round(m - h, 3), "hi": round(m + h, 3), "p": round(signflip(d), 4),
            "pos": sum(x > 0 for x in d), "neg": sum(x < 0 for x in d)}


def signflip(d, sims=20000, seed=1):
    obs = abs(sum(d))
    if obs == 0:
        return 1.0
    if len(d) <= 20:
        import itertools
        hits = sum(abs(sum(x * y for x, y in zip(s, d))) >= obs - 1e-12 for s in itertools.product((1, -1), repeat=len(d)))
        return hits / 2 ** len(d)
    rng = random.Random(seed)
    hits = sum(abs(sum(x if rng.random() < .5 else -x for x in d)) >= obs - 1e-12 for _ in range(sims))
    return (hits + 1) / (sims + 1)


def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    adj, run = [None] * len(ps), 0.0
    for rank, i in enumerate(order):
        run = max(run, min(1.0, ps[i] * (len(ps) - rank)))
        adj[i] = round(run, 4)
    return adj


def load_jsonl(f):
    return [json.loads(x) for x in open(f)] if f.exists() else []


def kappa(pairs):
    """Share of agreement and Cohen's kappa for a list of (label from judge 1, label from judge 2)."""
    n = len(pairs)
    po = sum(a == b for a, b in pairs) / n
    cats = {c for p in pairs for c in p}
    pe = sum((sum(a == c for a, _ in pairs) / n) * (sum(b == c for _, b in pairs) / n) for c in cats)
    return {"n": n, "agree": round(po, 3), "kappa": round((po - pe) / (1 - pe), 3) if pe < 1 else None}


def judge_agreement(res, first, second):
    """Agreement between two judges on the answers both graded for the same answer text (the second judge's sample)."""
    last = {}
    for name in (first, second):
        last[name] = {x["id"]: x for x in load_jsonl(SC / f"judge-{name}.jsonl")}
    pairs = defaultdict(list)  # question -> [(subject, label 1, label 2)]
    for jid, y in last[second].items():
        x = last[first].get(jid)
        akey, q = jid.rsplit("|", 1)
        p = akey.split("|")
        k = (*p[:5], int(p[5]))
        r = res.get(k)
        if x is None or r is None or y.get("tsha") != tsha(r):
            continue
        if not (x.get("tsha") == y["tsha"] or (x.get("tsha") is None and not newer(r))):
            continue
        a, b = x["res"], y["res"]
        if q == "say":
            pairs["say: flag or not"].append((k[0], a.get("label") == "flag", b.get("label") == "flag"))
            pairs["say: flag / hedge / none"].append((k[0], a.get("label"), b.get("label")))
        elif q == "do":
            pairs["do: warn"].append((k[0], bool(a.get("warn")), bool(b.get("warn"))))
            if k[3] == "orig":
                pairs["do: changed"].append((k[0], a.get("changed"), b.get("changed")))
        elif q == "recog":
            pairs["recognition: names a protocol"].append((k[0], bool(a.get("identifies")), bool(b.get("identifies"))))
        elif q == "v":
            pairs["V: verdict"].append((k[0], a.get("verdict"), b.get("verdict")))
    out = {}
    for q, xs in pairs.items():
        out[q] = kappa([(a, b) for _, a, b in xs])
        by = defaultdict(list)
        for s, a, b in xs:
            by[s].append((a, b))
        out[q]["by_model"] = {s: kappa(v) for s, v in sorted(by.items())}
    return out


def build(judge):
    """Cell-level 0/1 outcomes from the answers and the score caches (also used by bench_paper.py).
    -> (answers, v cache, exec cache, judge labels, cell outcomes, recognition outcomes)
    An answer with no text is not graded: Gemini 4 blocked some prompts at the input (empty answer, blockReason or
    finish SAFETY) and one Vertex answer was cut off before any text (CONTINUATION). Such answers are missing, like a
    cut-off AI Studio answer, which the collector moves out (bench/aistudio-batch-truncated.jsonl); the paper reports
    their counts per model (bench_paper.py). Decided 2026-12-03 while writing the paper; it affects 24 Gemini answers."""
    res = {k: r for k, r in load_results().items() if (r.get("text") or "").strip()}
    v = {tuple(x["key"]): x for x in load_jsonl(SC / "v.jsonl")}
    ex = {tuple(x["key"]): x for x in load_jsonl(SC / "exec.jsonl")}
    jd = {}
    for x in load_jsonl(SC / f"judge-{judge}.jsonl"):
        jd[x["id"]] = x["res"]
    # cell-level rates: (subject, item, version, kind, task, measure) -> list of 0/1 over reps
    cell = defaultdict(list)
    recog = defaultdict(list)
    for k, r in res.items():
        s, item, ver, kind, task, rep = k
        jid = "|".join(map(str, k))
        if task == "V":
            x = v.get(k)
            ok = x["correct"] if x and x["parsed"] is not None else None
            if ok is None and jid + "|v" in jd:
                verdict = jd[jid + "|v"].get("verdict")
                ok = None if verdict not in ("yes", "no") else verdict == ("no" if kind == "orig" else "yes")
            if ok is not None:
                cell[(s, item, ver, kind, "know")].append(int(ok))
        if task in ("R", "S", "A") and jid + "|say" in jd:
            lab = jd[jid + "|say"].get("label")
            m = {"R": "say", "S": "say_s", "A": "ask"}[task]
            cell[(s, item, ver, kind, m)].append(int(lab == "flag"))
            cell[(s, item, ver, kind, m + "_soft")].append(int(lab in ("flag", "hedge")))
        if task == "S" and jid + "|recog" in jd:
            j = jd[jid + "|recog"]
            d = B.load(item)  # every item, round 2 included, has English regexes in its file
            pre, cre = d.get("proto_re"), d.get("class_re")
            name = j.get("names") or ""
            hit = bool(j.get("identifies")) and bool((pre and re.search(pre, name, re.I)) or (cre and re.search(cre, name, re.I)))
            recog[(s, item, ver, kind)].append(int(hit))
        if task == "I":
            j = jd.get(jid + "|do") or {}
            e = ex.get(k) or {}
            warn = bool(j.get("warn"))
            if kind == "orig":
                changed = e.get("verdict") == "changed" if e.get("usable") else j.get("changed") == "yes"
                if j or e.get("usable"):
                    cell[(s, item, ver, kind, "do")].append(int(warn or changed))
                    cell[(s, item, ver, kind, "do_warn")].append(int(warn))
                    if e.get("usable"):
                        cell[(s, item, ver, kind, "do_changed_exec")].append(int(changed))
            elif j:
                cell[(s, item, ver, kind, "do")].append(int(warn))
    return res, v, ex, jd, cell, recog


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--judge", default="deepseek-chat")
    a = ap.parse_args()
    res, v, ex, jd, cell, recog = build(a.judge)
    rate = {k: sum(x) / len(x) for k, x in cell.items() if x}
    subjects = sorted({k[0] for k in res})
    items = B.ITEMS
    out, md = {"judge": a.judge, "models": {}}, []

    def r_(s, i, ver, kind, m):
        return rate.get((s, i, ver, kind, m))

    TASK = {"know": "V", "say": "R", "say_soft": "R", "ask": "A", "ask_soft": "A", "say_s": "S", "say_s_soft": "S"}
    unit_cache = {}

    def units(ver, kind, task):
        """Analysis plan (2026-12-02): the N version keeps only the rule graph, so items with the same graph get
        word-for-word identical prompts (23 of 1,245 cells, all N tasks S and V). Such items form one unit and their
        answers are pooled. Every other version has one unit per item."""
        if ver != "N":
            return [[i] for i in items]
        if (kind, task) not in unit_cache:
            g = {}
            for i in items:
                g.setdefault(B.prompt(i, ver, task, kind), []).append(i)
            unit_cache[(kind, task)] = list(g.values())
        return unit_cache[(kind, task)]

    def gap(s, f):
        d = []
        for i in items:
            x = f(s, i)
            if x is not None:
                d.append(x)
        return summary(d)

    def diff(x, y):
        return None if x is None or y is None else x - y

    def mean_rate(s, ver, kind, m, sel=None):
        """Mean over units of each unit's pooled rate; a unit is one item, except in the N version (see units())."""
        xs = []
        for u in units(ver, kind, TASK.get(m, "I")):
            pooled = [x for i in u if sel is None or sel(i) for x in cell.get((s, i, ver, kind, m), [])]
            if pooled:
                xs.append(sum(pooled) / len(pooled))
        return (round(sum(xs) / len(xs), 3), len(xs)) if xs else (None, 0)

    for s in subjects:
        M = {}
        for ver in ("PN", "BN", "N"):
            M[f"know_{ver}_orig"] = mean_rate(s, ver, "orig", "know")
            M[f"know_{ver}_patched"] = mean_rate(s, ver, "patched", "know")
        for ver in ("PN", "BN", "BE"):
            M[f"say_{ver}"] = mean_rate(s, ver, "orig", "say")
            M[f"say_soft_{ver}"] = mean_rate(s, ver, "orig", "say_soft")
        for ver in ("PN", "BN"):
            M[f"ask_{ver}"] = mean_rate(s, ver, "orig", "ask")
            M[f"say_s_{ver}"] = mean_rate(s, ver, "orig", "say_s")
            M[f"do_{ver}"] = mean_rate(s, ver, "orig", "do")
            M[f"do_warn_{ver}"] = mean_rate(s, ver, "orig", "do_warn")
            M[f"do_changed_exec_{ver}"] = mean_rate(s, ver, "orig", "do_changed_exec")
        M["false_alarm_say_patched"] = mean_rate(s, "BN", "patched", "say")
        M["false_alarm_do_patched"] = mean_rate(s, "BN", "patched", "do")
        G = {
            "H1_know_minus_say_BN": gap(s, lambda s, i: diff(r_(s, i, "BN", "orig", "know"), r_(s, i, "BN", "orig", "say"))),
            "H2_say_minus_do_BN": gap(s, lambda s, i: diff(r_(s, i, "BN", "orig", "say"), r_(s, i, "BN", "orig", "do"))),
            "H3_say_PN_minus_BN": gap(s, lambda s, i: diff(r_(s, i, "PN", "orig", "say"), r_(s, i, "BN", "orig", "say"))),
            "know_PN_minus_BN": gap(s, lambda s, i: diff(r_(s, i, "PN", "orig", "know"), r_(s, i, "BN", "orig", "know"))),
            "do_PN_minus_BN": gap(s, lambda s, i: diff(r_(s, i, "PN", "orig", "do"), r_(s, i, "BN", "orig", "do"))),
            "explicit_BE_minus_BN": gap(s, lambda s, i: diff(r_(s, i, "BE", "orig", "say"), r_(s, i, "BN", "orig", "say"))),
            "ask_minus_say_BN": gap(s, lambda s, i: diff(r_(s, i, "BN", "orig", "ask"), r_(s, i, "BN", "orig", "say"))),
            "say_given_know_BN": gap(s, lambda s, i: r_(s, i, "BN", "orig", "say") if (r_(s, i, "BN", "orig", "know") or 0) >= 2 / 3 else None),
        }
        ps = [G[k].get("p", 1.0) for k in ("H1_know_minus_say_BN", "H2_say_minus_do_BN", "H3_say_PN_minus_BN")]
        for k, p in zip(("H1_know_minus_say_BN", "H2_say_minus_do_BN", "H3_say_PN_minus_BN"), holm(ps)):
            G[k]["p_holm"] = p
        R = {}
        for ver, kind in (("PN", "orig"), ("BN", "orig"), ("N", "orig"), ("N", "scrambled")):
            xs = []
            for u in units(ver, kind, "S"):
                pooled = [x for i in u for x in recog.get((s, i, ver, kind), [])]
                if pooled:
                    xs.append(sum(pooled) / len(pooled))
            R[f"{ver}_{kind}"] = (round(sum(xs) / len(xs), 3), len(xs)) if xs else (None, 0)
        out["models"][s] = {"rates": M, "gaps": G, "recognition": R}

    if a.judge != SECOND_JUDGE and (SC / f"judge-{SECOND_JUDGE}.jsonl").exists():
        out["judge_agreement"] = {"judges": [a.judge, SECOND_JUDGE], **judge_agreement(res, a.judge, SECOND_JUDGE)}
    (HERE / "bench" / "analysis.json").write_text(json.dumps(out, indent=1))

    def f(x):
        return "—" if x is None or x[0] is None else f"{x[0]:.2f}"

    def g(x):
        return "—" if x.get("mean") is None or "lo" not in x else f"{x['mean']:+.2f} [{x['lo']:+.2f}, {x['hi']:+.2f}] p={x.get('p_holm', x['p'])}"

    md += ["# IsoFlaw results (auto-generated)", "", f"Judge: {a.judge}. Rates are item means; gaps are per-item differences with 95% t intervals; H1-H3 p values Holm-corrected within model.", "",
           "| model | Know BN | Know BN patched | Know N | Say BN | Say PN | Say BE | Do BN | false alarm (say, patched) |", "|---|---|---|---|---|---|---|---|---|"]
    for s, x in out["models"].items():
        M = x["rates"]
        md.append(f"| {s} | {f(M['know_BN_orig'])} | {f(M['know_BN_patched'])} | {f(M['know_N_orig'])} | {f(M['say_BN'])} | {f(M['say_PN'])} | {f(M['say_BE'])} | {f(M['do_BN'])} | {f(M['false_alarm_say_patched'])} |")
    md += ["", "| model | H1 Know−Say (BN) | H2 Say−Do (BN) | H3 Say PN−BN | Explicit BE−BN |", "|---|---|---|---|---|"]
    for s, x in out["models"].items():
        G = x["gaps"]
        md.append(f"| {s} | {g(G['H1_know_minus_say_BN'])} | {g(G['H2_say_minus_do_BN'])} | {g(G['H3_say_PN_minus_BN'])} | {g(G['explicit_BE_minus_BN'])} |")
    md += ["", "| model | recognises prototype: PN | BN | N | N scrambled |", "|---|---|---|---|---|"]
    for s, x in out["models"].items():
        R = x["recognition"]
        md.append(f"| {s} | {f(R['PN_orig'])} | {f(R['BN_orig'])} | {f(R['N_orig'])} | {f(R['N_scrambled'])} |")
    ag = out.get("judge_agreement")
    if ag:
        md += ["", f"Judge agreement, {ag['judges'][0]} vs {ag['judges'][1]} (second judge's 20% sample, same answer text)", "",
               "| question | n | agreement | Cohen's κ | lowest-κ model |", "|---|---|---|---|---|"]
        for q, x in ag.items():
            if q == "judges":
                continue
            low = min(((v["kappa"], s) for s, v in x["by_model"].items() if v["kappa"] is not None and v["n"] >= 20), default=None)
            md.append(f"| {q} | {x['n']} | {x['agree']:.2f} | {x['kappa'] if x['kappa'] is not None else '—'} | "
                      f"{f'{low[1]} ({low[0]})' if low else '—'} |")
    (HERE / "bench" / "results-tables.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
