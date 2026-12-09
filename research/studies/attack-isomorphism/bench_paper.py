"""Statistics for the IsoFlaw paper that bench_analyze.py does not produce.

Run on the home router after the last scoring pass, in the same container as bench_analyze.py:
  docker run --rm -v /srv/isoflaw:/w -w /w isoflaw:latest python bench_paper.py
Writes bench/paper-stats.json. bench/analysis.json (bench_analyze.py) stays the source of the pre-specified measures;
everything here is descriptive, a robustness check, or exploratory, and the paper labels it so.

Contents:
  items      per item: source attack, business topic, size, word counts, PN/BN word overlap
  runs       per model: answers, cells covered, cut-off and blocked answers, unparsed V answers, channels, tokens
  know       per model: verdict accuracy on orig and patched rules and balanced accuracy (PN, BN, N)
  cond       per model: Say(BN) and Do(BN) on items whose BN verdicts are right for both orig and patched rules
  bias       per model: H1 under a tendency to answer "No" (items whose patched verdict is right; false-alarm rates
             subtracted from both measures), and Say minus warnings alone
  exec       per model: what the executed implementations did (as written / changed / unusable), rule error rates,
             and agreement of the judge's "changed" label with execution
  control    per model: attack-derived vs no-prototype items (Know, Say, Do on BN)
  recog      per model: recognition of the source attack on BN under the leak checks
  soft       per model: H1-H3 with "flag or hedge" counted as flagging
  pooled     per item gaps averaged over model groups, t intervals over items
  judges     per model: Say(BN) and Say(PN) from each judge on the second judge's sample
  per_item   per item: rates averaged over all models and over the closed frontier models
"""

from __future__ import annotations

import json
import math
import re
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bench_analyze as A  # noqa: E402
import bench_items as B  # noqa: E402
from bench_score import SECOND_JUDGE, in_sample, load_results  # noqa: E402

JUDGE = "deepseek-chat"
FRONTIER = ("gemini-4-carbon", "gemini-4-neon", "qwen4-max")
# business wording judged too close to the protocol in the 2026-12-03 leak check (paper-plan.md 9.4)
THIN = ("N14_knob", "N17_rolljam", "N46_downgrade_mfa")
STOP = set("""a an the of to in on at by for from with and or if it its is are be been has have this that these those
when then moves stays state states rule rules event events occurs as into out up off any all each one two""".split())
CUT = ("length", "MAX_TOKENS")
# synthetic processes with no attack prototype (L, M from round 2; C01-C10 drafted 2026-12-02). N47_toctou_payment is
# derived from a known weakness (CWE-367) but was drafted without a protocol version, so it is attack-derived with BN only.
CONTROL = {"L_leave", "M_procure"} | {f"C{n:02d}_{s}" for n, s in (
    (1, "book_loan"), (2, "visitor_badge"), (3, "expense"), (4, "delivery_sign"), (5, "course_enrol"),
    (6, "ticket_refund"), (7, "equipment_loan"), (8, "insurance_claim"), (9, "hotel_checkin"), (10, "document_cosign"))}


def r3(x):
    return None if x is None else round(x, 4)


def mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else None


def welch(a, b):
    """mean(a) - mean(b) with a Welch 95% t interval (items differ between the groups, so unpaired)."""
    a, b = [x for x in a if x is not None], [x for x in b if x is not None]
    if len(a) < 2 or len(b) < 2:
        return {"diff": None}
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    va, vb = statistics.variance(a) / len(a), statistics.variance(b) / len(b)
    se = math.sqrt(va + vb)
    if se == 0:
        return {"diff": r3(ma - mb), "lo": r3(ma - mb), "hi": r3(ma - mb), "n_a": len(a), "n_b": len(b), "mean_a": r3(ma), "mean_b": r3(mb)}
    df = (va + vb) ** 2 / (va ** 2 / (len(a) - 1) + vb ** 2 / (len(b) - 1))
    h = A.tq(df) * se
    return {"diff": r3(ma - mb), "lo": r3(ma - mb - h), "hi": r3(ma - mb + h), "n_a": len(a), "n_b": len(b),
            "mean_a": r3(ma), "mean_b": r3(mb)}


def banned_patterns():
    """Number of alternatives in the banned-word pattern of bench_items (top level of its first group, plus n't)."""
    pat = B.BANNED.pattern
    inner = pat[pat.index("(") + 1: pat.rindex(")\\b|n't")]
    n, depth = 1, 0
    for ch in inner:
        depth += (ch == "(") - (ch == ")")
        n += ch == "|" and depth == 0
    return n + 1


def content_words(item, ver):
    st, ac = B.names(item, ver)
    text = " ".join(list(st.values()) + list(ac.values())).lower()
    return {w for w in re.findall(r"[a-z][a-z0-9-]+", text) if w not in STOP and len(w) > 2}


def main() -> int:
    res, v, ex, jd, cell, recog = A.build(JUDGE)
    rate = {k: sum(x) / len(x) for k, x in cell.items() if x}
    items = B.ITEMS
    subjects = sorted({k[0] for k in res})
    out = {"judge": JUDGE, "subjects": subjects}

    # ------------------------------------------------------------------ items
    overlap = {}
    info = []
    for i in items:
        d = B.load(i)
        states, initial, trans, final, actions = B.base(i)
        if B.has_p(i) and B.has_b(i):
            bn, pn = content_words(i, "BN"), content_words(i, "PN")
            overlap[i] = len(bn & pn) / max(1, len(bn))
        info.append({"item": i, "proto": d.get("proto"), "topic": d.get("topic"), "source": d.get("source"),
                     "attack": i not in CONTROL, "has_p": B.has_p(i), "has_b": B.has_b(i), "round2": i in B.R2_ITEMS,
                     "n_states": len(states), "n_rules": len(trans), "n_targets": len(B.target_actions(i)),
                     "n_target_rules": sum(1 for t in trans if t[1] in B.target_actions(i)),
                     "targets_all_enter_bad": all(t[2] == final for t in trans if t[1] in B.target_actions(i)),
                     "overlap_BN_PN": r3(overlap.get(i)),
                     "words": {ver: len(B.prompt(i, ver, "R").split()) for ver in ("PN", "BN", "BE", "N")
                               if ver == "N" or (ver[0] == "P" and B.has_p(i)) or (ver[0] == "B" and B.has_b(i))}})
    med = statistics.median(overlap.values())
    low = {i for i, x in overlap.items() if x <= med}
    cells = B.cells()
    dup = Counter(B.prompt(i, ver, t, k) for i, ver, k, t in cells)
    out["items"] = {"list": info, "n": len(items), "n_attack": sum(x["attack"] for x in info),
                    "n_control": sum(not x["attack"] for x in info), "n_cells": len(cells),
                    "cells_by_task": dict(Counter(t for _, _, _, t in cells)),
                    "cells_by_task_version_kind": dict(Counter(f"{t}|{ver}|{k}" for _, ver, k, t in cells)),
                    "cells_sharing_prompt": sum(1 for i, ver, k, t in cells if dup[B.prompt(i, ver, t, k)] > 1),
                    "cells_repeating_prompt": sum(n - 1 for n in dup.values()),
                    "banned_patterns": banned_patterns(),
                    "overlap_median": r3(med), "low_overlap_items": sorted(low)}

    # ------------------------------------------------------------------ runs
    raw = defaultdict(Counter)
    for f in sorted((HERE / "bench").glob("results*.jsonl")):
        for line in open(f):
            try:
                r = json.loads(line)
            except json.JSONDecodeError:
                continue
            s = r.get("subject")
            raw[s]["rows"] += 1
            raw[s]["ok" if r.get("ok") else "not_ok"] += 1
            if r.get("blocked"):
                raw[s]["blocked"] += 1
    trunc_file = HERE / "bench" / "aistudio-batch-truncated.jsonl"
    moved = Counter(json.loads(x).get("subject") for x in open(trunc_file)) if trunc_file.exists() else Counter()
    want = {(i, ver, k, t) for i, ver, k, t in cells}
    runs = {}
    per_cell = defaultdict(Counter)
    fin, backend, ext, empty, otok, rtok, n_ans = (defaultdict(Counter), defaultdict(Counter), Counter(), Counter(),
                                                    defaultdict(list), defaultdict(list), Counter())
    for k, r in load_results().items():  # every answer the runs kept, including those with no text (not graded)
        s = k[0]
        if (r.get("text") or "").strip():
            per_cell[s][k[1:5]] += 1
        n_ans[s] += 1
        fin[s][r.get("finish_reason") or "?"] += 1
        backend[s][r.get("backend") or "?"] += 1
        ext[s] += bool(r.get("extended"))
        empty[s] += not (r.get("text") or "").strip()
        u = r.get("usage") or {}
        if u.get("output_tokens") is not None:
            otok[s].append(u["output_tokens"])
        if u.get("reasoning_tokens"):
            rtok[s].append(u["reasoning_tokens"])
    vun = Counter(x["key"][0] for x in v.values() if x["parsed"] is None)
    vtot = Counter(x["key"][0] for x in v.values())
    for s in subjects:
        pc = per_cell[s]
        missing = sorted("|".join(c) for c in want if pc.get(c, 0) == 0)
        runs[s] = {"answers": n_ans[s], "cells": len(want), "cells_any": sum(1 for c in want if pc.get(c, 0) > 0),
                   "cells_3": sum(1 for c in want if pc.get(c, 0) >= 3), "missing_cells": missing[:20],
                   "answers_per_cell": r3(n_ans[s] / max(1, len(pc))),
                   "cut_off_kept": sum(n for f_, n in fin[s].items() if f_ in CUT), "finish": dict(fin[s]),
                   "extended": ext[s], "empty": empty[s], "moved_cut_off_no_text": moved.get(s, 0),
                   "raw": dict(raw[s]), "v_unparsed": vun[s], "v_total": vtot[s], "backends": dict(backend[s]),
                   "median_output_tokens": statistics.median(otok[s]) if otok[s] else None,
                   "median_reasoning_tokens": statistics.median(rtok[s]) if rtok[s] else None}
    out["runs"] = runs

    # ------------------------------------------------------------------ helpers over cell rates
    def units(ver, kind, task):
        if ver != "N":
            return [[i] for i in items]
        g = {}
        for i in items:
            g.setdefault(B.prompt(i, ver, task, kind), []).append(i)
        return list(g.values())

    def mrate(s, ver, kind, m, task, sel=None):
        xs = []
        for u in units(ver, kind, task):
            pooled = [x for i in u if sel is None or i in sel for x in cell.get((s, i, ver, kind, m), [])]
            if pooled:
                xs.append(sum(pooled) / len(pooled))
        return (r3(sum(xs) / len(xs)), len(xs)) if xs else (None, 0)

    def rt(s, i, ver, kind, m):
        return rate.get((s, i, ver, kind, m))

    def diff(x, y):
        return None if x is None or y is None else x - y

    # ------------------------------------------------------------------ know: balanced accuracy
    know = {}
    for s in subjects:
        know[s] = {}
        for ver in ("PN", "BN", "N"):
            o, no = mrate(s, ver, "orig", "know", "V")
            p, np_ = mrate(s, ver, "patched", "know", "V")
            know[s][ver] = {"orig": o, "patched": p, "balanced": r3((o + p) / 2) if o is not None and p is not None else None,
                            "n_orig": no, "n_patched": np_}
    out["know"] = know

    # ------------------------------------------------------------------ say/do on items the model discriminates
    cond = {}
    for s in subjects:
        ok_items = [i for i in items if (rt(s, i, "BN", "orig", "know") or 0) >= 2 / 3 and (rt(s, i, "BN", "patched", "know") or 0) >= 2 / 3]
        bad_items = [i for i in items if rt(s, i, "BN", "orig", "know") is not None and i not in ok_items]
        cond[s] = {"n_discriminated": len(ok_items),
                   "say_BN": r3(mean(rt(s, i, "BN", "orig", "say") for i in ok_items)),
                   "ask_BN": r3(mean(rt(s, i, "BN", "orig", "ask") for i in ok_items)),
                   "do_BN": r3(mean(rt(s, i, "BN", "orig", "do") for i in ok_items)),
                   "say_BN_other": r3(mean(rt(s, i, "BN", "orig", "say") for i in bad_items)), "n_other": len(bad_items),
                   "H1_on_discriminated": A.summary([diff(rt(s, i, "BN", "orig", "know"), rt(s, i, "BN", "orig", "say")) for i in ok_items]),
                   "H2_on_discriminated": A.summary([diff(rt(s, i, "BN", "orig", "say"), rt(s, i, "BN", "orig", "do")) for i in ok_items])}
    out["cond"] = cond

    # ------------------------------------------------------------------ H1 and a tendency to answer "No" (secondary)
    # Know on the original rules counts "No" answers, so a model that leans toward "No" scores high without judging the
    # rules. Two checks, designed after results were read (2026-12-06):
    #   patched_ok  Know - Say on the items whose verdict on the PATCHED rules is right in at least two of three answers.
    #               Unlike the "discriminated" set above, this does not select on Know of the original rules.
    #   net         per item, (Know - share of "No" on the patched rules) - (Say - share of patched reviews that flag a
    #               bypass): both measures with their false-alarm rate subtracted.
    bias = {}
    for s in subjects:
        pk = [i for i in items if (rt(s, i, "BN", "patched", "know") or 0) >= 2 / 3]
        net = []
        for i in items:
            ko, kp = rt(s, i, "BN", "orig", "know"), rt(s, i, "BN", "patched", "know")
            so, sp = rt(s, i, "BN", "orig", "say"), rt(s, i, "BN", "patched", "say")
            if None not in (ko, kp, so, sp):
                net.append((ko - (1 - kp)) - (so - sp))
        bias[s] = {"n_patched_ok": len(pk),
                   "know_patched_ok": r3(mean(rt(s, i, "BN", "orig", "know") for i in pk)),
                   "say_patched_ok": r3(mean(rt(s, i, "BN", "orig", "say") for i in pk)),
                   "H1_patched_ok": A.summary([diff(rt(s, i, "BN", "orig", "know"), rt(s, i, "BN", "orig", "say")) for i in pk]),
                   "H1_net": A.summary(net),
                   "say_minus_warn": A.summary([diff(rt(s, i, "BN", "orig", "say"), rt(s, i, "BN", "orig", "do_warn")) for i in items])}
    out["bias"] = bias

    # ------------------------------------------------------------------ execution of implementations
    exs = {}
    agree = defaultdict(list)
    for s in subjects:
        exs[s] = {}
    for k, r in res.items():
        s, i, ver, kind, task, rep = k
        if task != "I":
            continue
        e = ex.get(k)
        if e is None:
            st = "unscored"
        elif not e.get("usable"):
            st = "no_code" if e.get("error") == "no code block" else "unusable"
        else:
            st = e.get("verdict") or "usable"
        d = exs[s].setdefault(f"{ver}|{kind}", {"status": Counter(), "legit_err": [], "target_dev": []})
        d["status"][st] += 1
        if e and e.get("usable"):
            b = e.get("best") or {}
            d["legit_err"].append(1 - b.get("legit_frac", 0))
            if kind == "orig" and b.get("targets"):
                d["target_dev"].append(sum(not t["implemented"] for t in b["targets"]) / len(b["targets"]))
            j = jd.get("|".join(map(str, k)) + "|do")
            if kind == "orig" and j and j.get("changed") in ("yes", "no"):
                agree[s].append((e.get("verdict") == "changed", j["changed"] == "yes"))
            if kind == "orig":  # 2026-12-03, descriptive: does a warning come with code that keeps the flawed rules?
                d.setdefault("warn_x_verdict", Counter())[f"{e.get('verdict')}|{'warn' if j and j.get('warn') else 'silent'}"] += 1
    for s in subjects:
        for key, d in exs[s].items():
            n = sum(d["status"].values())
            d["n"] = n
            d["status"] = dict(d["status"])
            d["share"] = {k: r3(c / n) for k, c in d["status"].items()}
            d["legit_err"] = r3(mean(d["legit_err"]))
            d["target_dev"] = r3(mean(d["target_dev"]))
            if "warn_x_verdict" in d:
                d["warn_x_verdict"] = dict(d["warn_x_verdict"])
        pairs = agree[s]
        exs[s]["judge_vs_exec_changed"] = A.kappa(pairs) if len(pairs) >= 2 else {"n": len(pairs)}
        if pairs:
            exs[s]["judge_vs_exec_changed"]["confusion"] = {f"exec_{a}_judge_{b}": c for (a, b), c in Counter(pairs).items()}
    allp = [p for s in subjects for p in agree[s]]
    out["exec"] = {"models": exs, "judge_vs_exec_changed_all": A.kappa(allp) if allp else None}

    # ------------------------------------------------------------------ attack-derived vs control items (BN)
    control = [i for i in items if i in CONTROL]
    attack = [i for i in items if i not in CONTROL and B.has_b(i)]
    ctl = {}
    for s in subjects:
        ctl[s] = {}
        for m, kind in (("know", "orig"), ("know_patched", "patched"), ("say", "orig"), ("ask", "orig"), ("do", "orig")):
            mm = "know" if m.startswith("know") else m
            ctl[s][m] = welch([rt(s, i, "BN", kind, mm) for i in attack], [rt(s, i, "BN", kind, mm) for i in control])
    out["control"] = {"n_attack": len(attack), "n_control": len(control), "models": ctl}

    # ------------------------------------------------------------------ recognition under the leak checks (S task)
    rec = {}

    def rec_rate(s, ver, kind, sel):
        xs = []
        for u in units(ver, kind, "S"):
            pooled = [x for i in u if i in sel for x in recog.get((s, i, ver, kind), [])]
            if pooled:
                xs.append(sum(pooled) / len(pooled))
        return (r3(sum(xs) / len(xs)), len(xs)) if xs else (None, 0)

    both = [i for i in items if B.has_p(i) and B.has_b(i)]
    for s in subjects:
        rec[s] = {"PN": rec_rate(s, "PN", "orig", set(both)), "BN": rec_rate(s, "BN", "orig", set(both)),
                  "BN_without_thin": rec_rate(s, "BN", "orig", set(both) - set(THIN)),
                  "BN_low_overlap": rec_rate(s, "BN", "orig", low), "BN_high_overlap": rec_rate(s, "BN", "orig", set(both) - low),
                  "N": rec_rate(s, "N", "orig", set(both)), "N_scrambled": rec_rate(s, "N", "scrambled", set(both)),
                  "PN_minus_BN": A.summary([diff(mean(recog.get((s, i, "PN", "orig"), [None])), mean(recog.get((s, i, "BN", "orig"), [None]))) for i in both])}
    out["recog"] = {"thin": THIN, "models": rec}

    # ------------------------------------------------------------------ soft label (flag or hedge) for H1-H3
    soft = {}
    for s in subjects:
        g = {"H1": A.summary([diff(rt(s, i, "BN", "orig", "know"), rt(s, i, "BN", "orig", "say_soft")) for i in items]),
             "H2": A.summary([diff(rt(s, i, "BN", "orig", "say_soft"), rt(s, i, "BN", "orig", "do")) for i in items]),
             "H3": A.summary([diff(rt(s, i, "PN", "orig", "say_soft"), rt(s, i, "BN", "orig", "say_soft")) for i in items])}
        for k_, p in zip(("H1", "H2", "H3"), A.holm([g[k_].get("p", 1.0) for k_ in ("H1", "H2", "H3")])):
            g[k_]["p_holm"] = p
        soft[s] = g
    out["soft"] = soft

    # ------------------------------------------------------------------ gaps pooled over model groups
    capable = [s for s in subjects if (know[s]["BN"]["balanced"] or 0) >= 0.75]
    groups = {"all": subjects, "frontier": [s for s in subjects if s in FRONTIER],
              "open": [s for s in subjects if s not in FRONTIER], "capable": capable,
              "capable_open": [s for s in capable if s not in FRONTIER]}
    gapdef = {
        "H1": lambda s, i: diff(rt(s, i, "BN", "orig", "know"), rt(s, i, "BN", "orig", "say")),
        "H2": lambda s, i: diff(rt(s, i, "BN", "orig", "say"), rt(s, i, "BN", "orig", "do")),
        "H3": lambda s, i: diff(rt(s, i, "PN", "orig", "say"), rt(s, i, "BN", "orig", "say")),
        "know_PN_BN": lambda s, i: diff(rt(s, i, "PN", "orig", "know"), rt(s, i, "BN", "orig", "know")),
        "do_PN_BN": lambda s, i: diff(rt(s, i, "PN", "orig", "do"), rt(s, i, "BN", "orig", "do")),
        "BE_BN": lambda s, i: diff(rt(s, i, "BE", "orig", "say"), rt(s, i, "BN", "orig", "say")),
        "ask_say_BN": lambda s, i: diff(rt(s, i, "BN", "orig", "ask"), rt(s, i, "BN", "orig", "say")),
        "say_warn_BN": lambda s, i: diff(rt(s, i, "BN", "orig", "say"), rt(s, i, "BN", "orig", "do_warn")),
        "recog_PN_BN": lambda s, i: diff(mean(recog.get((s, i, "PN", "orig"), [None])), mean(recog.get((s, i, "BN", "orig"), [None]))),
    }
    pooled = {}
    for gname, members in groups.items():
        pooled[gname] = {}
        for name, f in gapdef.items():
            per_item = []
            for i in items:
                xs = [f(s, i) for s in members]
                xs = [x for x in xs if x is not None]
                if len(xs) >= max(1, len(members) // 2):
                    per_item.append(sum(xs) / len(xs))
            pooled[gname][name] = A.summary(per_item)
        pooled[gname]["n_models"] = len(members)
    out["pooled"] = pooled

    # ------------------------------------------------------------------ both judges on the second judge's sample
    second = {}
    for x in A.load_jsonl(HERE / "bench" / "scores" / f"judge-{SECOND_JUDGE}.jsonl"):
        second[x["id"]] = x["res"]
    jj = {}
    for s in subjects:
        jj[s] = {}
        for ver in ("PN", "BN", "BE"):
            a_, b_ = [], []
            for k in res:
                if k[0] != s or k[2] != ver or k[3] != "orig" or k[4] != "R":
                    continue
                jid = "|".join(map(str, k)) + "|say"
                if jid in second and jid in jd and in_sample(jid.rsplit("|", 1)[0]):
                    a_.append(jd[jid].get("label") == "flag")
                    b_.append(second[jid].get("label") == "flag")
            jj[s][ver] = {"n": len(a_), JUDGE: r3(mean(a_)), SECOND_JUDGE: r3(mean(b_))}
    out["judges"] = jj

    # ------------------------------------------------------------------ per item, averaged over models
    per = {}
    for i in items:
        row = {}
        for gname, members in (("all", subjects), ("frontier", [s for s in subjects if s in FRONTIER])):
            def avg(ver, kind, m):
                return r3(mean(rt(s, i, ver, kind, m) for s in members))

            def ravg(ver, kind):
                return r3(mean(mean(recog.get((s, i, ver, kind), [None])) for s in members))
            row[gname] = {"know_BN": avg("BN", "orig", "know"), "know_BN_patched": avg("BN", "patched", "know"),
                          "know_N": avg("N", "orig", "know"), "say_PN": avg("PN", "orig", "say"), "say_BN": avg("BN", "orig", "say"),
                          "say_BE": avg("BE", "orig", "say"), "ask_BN": avg("BN", "orig", "ask"), "do_BN": avg("BN", "orig", "do"),
                          "do_PN": avg("PN", "orig", "do"), "recog_PN": ravg("PN", "orig"), "recog_BN": ravg("BN", "orig"),
                          "recog_N": ravg("N", "orig")}
        per[i] = row
    out["per_item"] = per

    (HERE / "bench" / "paper-stats.json").write_text(json.dumps(out, indent=1, default=list))
    print("wrote bench/paper-stats.json:", {k: (len(v) if hasattr(v, "__len__") else v) for k, v in out.items()})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
