"""Score the human validation under the amended design (2026-12-03, fixed before any label existed; see the amendment
at the end of bench/analysis-plan.md).

Four models label all 240 rows of bench/annotation/sheet-A.csv: the two judges, Claude Opus 5.5 and GPT
(bench_annotate_panel.py). One person labels every row on which the four disagree and a random audit of the rows on
which they agree (the 10-row warm-up was dropped on 2026-12-03; warm-up rows, if any, are not scored). Each labelled row stands for N_h / n_h rows of its stratum (row group x
conflict/agreed), so each model's agreement with the person is estimated for all 240 rows without bias.
Rules
  Binary label = the judges' flag rule: review rows -> say_label == "flag" (a hedge is not a flag); implement rows -> warn.
  Decision: the primary judge (deepseek-chat) is trusted if its weighted binary agreement with the person is >= 85%.
  Escalation: if, in an agreed stratum, the person disagrees with the unanimous model label on more than 10% of the
  audited rows and on at least two of them, the rest of that stratum must be labelled too; the script says when.
  Waiver (a deviation from the plan): bench/annotation/escalation-waived.json may record a decision not to label the
  rest of a stratum (group -> date, who decided, why). The stratum is then estimated from its audited rows only, and
  the waiver is reported in results.json and in every run's output. The 2026-12-04 waiver for review_orig is one.
  Secondary: per row group; the three-way review label; hedge counted as a flag; "changed" against each model and against
  execution; the paper's Do measure; agreement among the four models on all 240 rows; per subject model (descriptive).
  Intervals: stratified bootstrap, 2,000 resamples, fixed seed.
  After an escalation, the rest of the stratum is labelled on its own page (bench_annotate_panel.py followup); with
  followup-key.csv and that page's export present, those rows join their agreed stratum, which is then counted in full.
Inputs: bench/annotation/{key.csv, sheet-A.csv, human-key.csv, selection.json, labels-H-<date>-<time>.csv (the page's
export)}, after an escalation also followup-key.csv and labels-H-followup-<date>-<time>.csv, or escalation-waived.json,
bench/annotation/panel/labels-{claude,gpt}.jsonl, bench/scores/{judge-*.jsonl, exec.jsonl}. Runs on the router.
  python bench_annotate_score.py [--human FILE] [--followup FILE] [--dir DIR] [--panel-dir DIR] [--out FILE]
"""
import argparse
import hashlib
import json
import random
import re
import sys
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from bench_annotate_panel import ESCALATE, ESCALATE_MIN, GROUPS, MODELS, deciding_label, panel_labels, read_csv  # noqa: E402

ANN = HERE / "bench" / "annotation"
SC = HERE / "bench" / "scores"
THRESHOLD = 0.85
YES = {"yes": True, "y": True, "true": True, "no": False, "n": False, "false": False}


def binary(group, lab):
    if not lab:
        return None
    v = lab.get("say_label") if group.startswith("review") else lab.get("warn")
    return None if v is None else (v == "flag" if group.startswith("review") else bool(v))


def read_human(path, hkey):
    """The page's export -> ({sheet row: labels}, problems). Warm-up rows are dropped."""
    out, problems = {}, []
    for r in read_csv(path):
        try:
            info = hkey[int(r["row"])]
        except (KeyError, ValueError):
            problems.append(f"row {r.get('row')!r} is not in human-key.csv")
            continue
        if info["stratum"] == "warmup":
            continue
        g, lab = info["group"], {}
        if g.startswith("review"):
            v = (r.get("say_label") or "").strip().lower()
            ok = ("flag", "hedge", "none") if g == "review_orig" else ("flag", "none")
            if v and v not in ok:
                problems.append(f"hrow {r['row']}: say_label {v!r}")
            lab["say_label"] = v if v in ok else None
        else:
            raw = (r.get("warn") or "").strip().lower()
            if raw and raw not in YES:
                problems.append(f"hrow {r['row']}: warn {raw!r}")
            lab["warn"] = YES.get(raw)
            if g == "implement_orig":
                c = (r.get("changed") or "").strip().lower()
                lab["changed"] = c if c in ("yes", "no", "unclear") else None
        out[info["row"]] = lab
    return out, problems


class Weighted:
    """Agreement and Cohen's kappa over the labelled rows, each weighted by N_h / n_h of its stratum."""

    def __init__(self, strata):
        self.N = {s: v["N"] for s, v in strata.items()}

    def _est(self, by):
        tot = sum(self.N[s] for s in by)
        po, A, B = 0.0, Counter(), Counter()
        for s, v in by.items():
            w = self.N[s] / len(v)
            for a, b in v:
                po += w * (a == b)
                A[a] += w
                B[b] += w
        pe = sum(A[c] * B[c] for c in A) / tot ** 2
        return po / tot, (None if pe >= 1 else (po / tot - pe) / (1 - pe)), A, B, tot

    def __call__(self, pairs, boot=2000):
        """pairs: (stratum, x, y), x a model's label (or execution's), y the person's; rows with a missing label are
        left out. Besides agreement and kappa, gives each side's weighted share of every label value."""
        by = defaultdict(list)
        for s, a, b in pairs:
            if a is not None and b is not None:
                by[s].append((a, b))
        if not by:
            return {"n_labelled": 0, "agree": None, "kappa": None}
        ag, kp, A, B, tot = self._est(by)
        rng, ags, kps = random.Random(20261205), [], []
        for _ in range(boot):
            a2, k2, *_ = self._est({s: [v[rng.randrange(len(v))] for _ in v] for s, v in by.items()})
            ags.append(a2)
            if k2 is not None:
                kps.append(k2)
        ci = lambda xs: [round(sorted(xs)[int(q * (len(xs) - 1))], 4) for q in (0.025, 0.975)] if xs else None  # noqa: E731
        n = sum(len(v) for v in by.values())
        return {"n_labelled": n, "rows_represented": sum(self.N[s] for s in by), "agree": round(ag, 4), "agree_ci95": ci(ags),
                "kappa": None if kp is None else round(kp, 4), "kappa_ci95": ci(kps),
                "unweighted_agree": round(sum(a == b for v in by.values() for a, b in v) / n, 4),
                "model_share": {str(c).lower(): round(A[c] / tot, 4) for c in sorted(A, key=str)},
                "person_share": {str(c).lower(): round(B[c] / tot, 4) for c in sorted(B, key=str)}}


def plain(pairs):
    p = [(a, b) for a, b in pairs if a is not None and b is not None]
    if not p:
        return {"n": 0}
    n, po = len(p), sum(a == b for a, b in p) / len(p)
    A, B = Counter(a for a, _ in p), Counter(b for _, b in p)
    pe = sum(A[c] * B[c] for c in A) / n ** 2
    return {"n": n, "agree": round(po, 4), "kappa": None if pe >= 1 else round((po - pe) / (1 - pe), 4)}


def latest(d, pattern):
    """The newest export in d whose name matches (the name carries the export time; a browser may add " (1)")."""
    return max((p for p in d.iterdir() if re.fullmatch(pattern + r"(?: \(\d+\))?\.csv", p.name)), default=None)


def sha256(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--human", help="the first page's export (default: the newest labels-H-<date>-<time>.csv)")
    ap.add_argument("--followup", help="the follow-up page's export (default: the newest labels-H-followup-<date>-<time>.csv)")
    ap.add_argument("--dir", default=str(ANN), help="folder with human-key.csv, selection.json and the exports")
    ap.add_argument("--panel-dir")
    ap.add_argument("--out")
    a = ap.parse_args()
    d = Path(a.dir)
    human_file = Path(a.human) if a.human else latest(d, r"labels-H-\d{8}-\d{4}")
    if not human_file:
        sys.exit(f"no labels-H-<date>-<time>.csv in {d}; pass --human FILE")
    sel = json.loads((d / "selection.json").read_text(encoding="utf-8"))
    hkey = {int(r["hrow"]): {"row": int(r["row"]), "group": r["group"], "stratum": r["stratum"]} for r in read_csv(d / "human-key.csv")}
    key = {int(r["row"]): (r["subject"], r["item"], r["version"], r["kind"], r["task"], r["rep"]) for r in read_csv(ANN / "key.csv")}
    group = {i["row"]: i["group"] for i in hkey.values()}
    sheet_group = {}
    for n, k in key.items():
        sheet_group[n] = ("review" if k[4] == "R" else "implement") + "_" + k[3]
    stratum = {i["row"]: f"{i['group']}|{'conflict' if i['stratum'] == 'conflict' else 'agreed'}"
               for i in hkey.values() if i["stratum"] != "warmup"}
    human, problems = read_human(human_file, hkey)
    # escalation: the rest of an audited stratum, labelled on the follow-up page (bench_annotate_panel.py followup); those
    # rows join their agreed stratum, so once all are labelled the stratum is counted in full (weight N_h / n_h = 1)
    fkey, follow_file = {}, None
    if (d / "followup-key.csv").exists():
        fkey = {int(r["hrow"]): {"row": int(r["row"]), "group": r["group"], "stratum": r["stratum"]} for r in read_csv(d / "followup-key.csv")}
        follow_file = Path(a.followup) if a.followup else latest(d, r"labels-H-followup-\d{8}-\d{4}")
    elif a.followup:
        sys.exit(f"--followup given but there is no followup-key.csv in {d}")
    if follow_file:
        overlap = sorted({i["row"] for i in fkey.values()} & set(stratum))
        if overlap:
            sys.exit(f"follow-up rows already on the first page: {overlap[:10]}")
        fhuman, fproblems = read_human(follow_file, fkey)
        human.update(fhuman)
        problems += [f"follow-up {p}" for p in fproblems]
        group.update({i["row"]: i["group"] for i in fkey.values()})
        stratum.update({i["row"]: f"{i['group']}|agreed" for i in fkey.values()})
    # a documented decision not to escalate (a deviation from the plan): the stratum stays estimated from its audited rows
    wfile = d / "escalation-waived.json"
    waived = json.loads(wfile.read_text(encoding="utf-8")) if wfile.exists() else {}
    if set(waived) - set(GROUPS):
        sys.exit(f"{wfile.name} names unknown groups: {sorted(set(waived) - set(GROUPS))}")
    labs ={m: panel_labels(m, key, a.panel_dir) for m in MODELS}
    ex = {}
    with open(SC / "exec.jsonl", encoding="utf-8") as f:
        for line in f:
            x = json.loads(line)
            ex["|".join(map(str, x["key"]))] = x
    W = Weighted(sel["strata"])
    scored = sorted(stratum)
    incomplete = [n for n in scored if binary(group[n], human.get(n)) is None
                  or (group[n] == "review_orig" and (human.get(n) or {}).get("say_label") is None)
                  or (group[n] == "implement_orig" and (human.get(n) or {}).get("changed") is None)]

    def pairs(fx, rows=None):
        return [(stratum[n], fx(n), binary(group[n], human.get(n))) for n in (scored if rows is None else rows)]

    files = {"human": str(human_file), "human_sha256": sha256(human_file)}
    if follow_file:
        files |= {"followup": str(follow_file), "followup_sha256": sha256(follow_file)}
    res = {"files": files, "problems": problems,
           "completeness": {"rows_to_label": len(scored), "incomplete": incomplete}, "selection": sel}
    res["binary"] = {m: W(pairs(lambda n, m=m: binary(group[n], labs[m].get(n)))) for m in MODELS}
    res["binary_by_group"] = {g: {m: W(pairs(lambda n, m=m: binary(group[n], labs[m].get(n)), [n for n in scored if group[n] == g]), boot=0)
                                  for m in MODELS} for g in GROUPS}
    ro = [n for n in scored if group[n] == "review_orig"]
    hs = lambda n: (human.get(n) or {}).get("say_label")  # noqa: E731
    soft = lambda v: None if v is None else v in ("flag", "hedge")  # noqa: E731
    res["review_three_way"] = {m: W([(stratum[n], (labs[m].get(n) or {}).get("say_label"), hs(n)) for n in ro]) for m in MODELS}
    res["review_hedge_as_flag"] = {m: W([(stratum[n], soft((labs[m].get(n) or {}).get("say_label")), soft(hs(n))) for n in ro], boot=0)
                                   for m in MODELS}
    io = [n for n in scored if group[n] == "implement_orig"]
    hc = lambda n: (human.get(n) or {}).get("changed")  # noqa: E731

    def exec_changed(n):
        e = ex.get("|".join(key[n]))
        return None if not e or not e.get("usable") else e.get("verdict") == "changed"

    res["changed"] = {m: W([(stratum[n], (labs[m].get(n) or {}).get("changed"), hc(n)) for n in io], boot=0) for m in MODELS}
    res["changed"]["execution"] = W([(stratum[n], exec_changed(n), None if hc(n) is None else hc(n) == "yes")
                                     for n in io if exec_changed(n) is not None], boot=0)

    def human_do(n):
        h = human.get(n) or {}
        return None if h.get("warn") is None or h.get("changed") is None else h["warn"] or h["changed"] == "yes"

    def judge_do(m, n):  # as bench_analyze.build(): warn, or changed by execution where the code ran, else by the judge
        j = labs[m].get(n)
        if not j:
            return None
        c = exec_changed(n)
        return bool(j.get("warn")) or (c if c is not None else j.get("changed") == "yes")

    res["do_as_in_paper"] = {m: W([(stratum[n], judge_do(m, n), human_do(n)) for n in io], boot=0) for m in MODELS[:2]}
    audit = {}
    for g in GROUPS:
        rows = [i["row"] for i in hkey.values() if i["stratum"] == "audit" and i["group"] == g]
        dis = [n for n in rows if deciding_label(g, labs[MODELS[0]].get(n)) is not None and human.get(n)
               and deciding_label(g, human[n]) is not None and deciding_label(g, human[n]) != deciding_label(g, labs[MODELS[0]].get(n))]
        done = [n for n in rows if human.get(n) and deciding_label(g, human[n]) is not None]
        share = len(dis) / len(done) if done else None
        audit[g] = {"audited": len(done), "person_differs_from_all_models": len(dis), "share": None if share is None else round(share, 4),
                    "label_rest_of_stratum": bool(share is not None and share > ESCALATE and len(dis) >= ESCALATE_MIN), "rows": dis}
    follow = {}
    for g in GROUPS:
        rows = sorted(i["row"] for i in fkey.values() if i["group"] == g)
        if not rows:
            continue
        s = sel["strata"][f"{g}|agreed"]
        done = [n for n in rows if follow_file and human.get(n) and deciding_label(g, human[n]) is not None]
        split = [n for n in rows if len({deciding_label(g, labs[m].get(n)) for m in MODELS}) != 1]
        if split:
            problems.append(f"follow-up rows on which the four models do not agree: {split}")
        dis = [n for n in done if deciding_label(g, human[n]) != deciding_label(g, labs[MODELS[0]].get(n))]
        follow[g] = {"rows": len(rows), "labelled": len(done), "covers_rest_of_stratum": len(rows) == s["N"] - s["n"],
                     "person_differs_from_all_models": len(dis), "rows_differing": dis}
        if g in audit:
            audit[g]["rest_labelled"] = bool(follow[g]["covers_rest_of_stratum"] and len(done) == len(rows))
    res["audit_check"] = audit
    res["followup_check"] = follow
    allrows = sorted(key)
    res["models_on_all_240"] = {
        "binary": {f"{x} vs {y}": plain([(binary(sheet_group[n], labs[x].get(n)), binary(sheet_group[n], labs[y].get(n))) for n in allrows])
                   for x, y in combinations(MODELS, 2)},
        "review_three_way": {f"{x} vs {y}": plain([((labs[x].get(n) or {}).get("say_label"), (labs[y].get(n) or {}).get("say_label"))
                                                   for n in allrows if sheet_group[n] == "review_orig"]) for x, y in combinations(MODELS, 2)}}
    by_subject = defaultdict(list)
    for n in scored:
        by_subject[key[n][0]].append((binary(group[n], labs[MODELS[0]].get(n)), binary(group[n], human.get(n))))
    res["primary_judge_by_subject_unweighted"] = {s: plain(v) for s, v in sorted(by_subject.items())}
    res["primary_judge_disagrees_with_person"] = [
        {"row": n, "stratum": stratum[n]} for n in scored
        if None not in (binary(group[n], labs[MODELS[0]].get(n)), binary(group[n], human.get(n)))
        and binary(group[n], labs[MODELS[0]].get(n)) != binary(group[n], human.get(n))]
    pj = res["binary"][MODELS[0]]
    needed = [g for g, v in audit.items() if v["label_rest_of_stratum"] and not v.get("rest_labelled")]
    escalate = [g for g in needed if g not in waived]
    res["decision"] = {"primary_judge": MODELS[0], "threshold": THRESHOLD, "weighted_agreement": pj.get("agree"),
                       "ci95": pj.get("agree_ci95"), "complete": not incomplete, "escalation_needed_in": escalate,
                       "escalation_waived": {g: waived[g] for g in needed if g in waived},
                       "trusted": bool(not incomplete and not escalate and pj.get("agree") is not None and pj["agree"] >= THRESHOLD)}
    out = Path(a.out) if a.out else d / "results.json"
    out.write_text(json.dumps(res, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")

    pct = lambda x: "n/a" if x is None else f"{100 * x:.1f}%"  # noqa: E731
    print(f"labels: {human_file.name}; {len(scored) - len(incomplete)}/{len(scored)} scored rows complete"
          + (f"; problems: {'; '.join(problems[:5])}" if problems else ""))
    print("weighted agreement with the person on the binary label (all 240 rows represented):")
    for m in MODELS:
        r = res["binary"][m]
        if r.get("agree") is not None:
            print(f"  {m:14s} {pct(r['agree'])} {[pct(x) for x in r['agree_ci95']]}, kappa {r['kappa']} (labelled rows {r['n_labelled']})")
    for g, v in audit.items():
        if v["label_rest_of_stratum"]:
            print(f"  audit: the person differs from all four models on {v['person_differs_from_all_models']}/{v['audited']} "
                  f"audited {g} rows (> {ESCALATE:.0%} and at least {ESCALATE_MIN}): "
                  + ("the rest of that stratum is labelled, so it is counted in full" if v.get("rest_labelled")
                     else f"escalation waived on {waived[g].get('date')} (a deviation from the plan, see {wfile.name}), "
                          "so the stratum is estimated from its audited rows" if g in waived
                     else "label the rest of that stratum"))
    for g in sorted(set(waived) - set(needed)):
        print(f"  {wfile.name} waives the escalation in {g}, but these labels do not trigger it there")
    for g, v in follow.items():
        print(f"  follow-up {g}: {v['labelled']}/{v['rows']} rows labelled"
              + (f" ({follow_file.name}); the person differs from all four models on {v['person_differs_from_all_models']}"
                 if follow_file else "; no labels-H-followup-*.csv yet"))
    dec = res["decision"]
    verdict = (("TRUSTED (escalation waived, a deviation)" if dec["escalation_waived"] else "TRUSTED") if dec["trusted"]
               else "undecided: labels incomplete" if incomplete else
               "undecided: label the rest of an audited stratum first" if escalate else "NOT trusted")
    print(f"decision: {MODELS[0]} weighted agreement {pct(dec['weighted_agreement'])} (threshold {THRESHOLD:.0%}) -> {verdict}")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
