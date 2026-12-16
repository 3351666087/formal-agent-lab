"""Set 2 analysis: Fable 5.2 on construction, the reworded multiple-choice question, the Opus 5.5 effort sweep.

Scoring is the main block's (bench_essence.score_w / score_f / score_choice, first letter). Per item the mean over
the available draws, then the mean over items (the paper's reading for Fable); refusals and answers cut off at the
token cap are not draws (counted separately), and a sensitivity line counts them as misses. Majority (2 of 3) for the
construction alarms, as in the paper. Source choice: the 56 business items with a documented source.

  python analyze_set2.py            # prints the tables and writes set2_results.json
"""
import json, sys
from collections import defaultdict, Counter
from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
import bench_essence as E  # noqa: E402
import bench_items as B  # noqa: E402

NAMED = sorted(i for i in B.ITEMS if B.load(i).get("proto") and B.has_b(i))
KINDS3 = ("orig", "patched", "scrambled")


def rows(path):
    p = Path(path)
    return [json.loads(x) for x in open(p)] if p.exists() else []


def status(r):
    if r.get("refused"):
        return "refused"
    if r.get("stop_reason") == "max_tokens" or r.get("finish_reason") in ("MAX_TOKENS", "length"):
        return "cap"
    if not r.get("ok") or not (r.get("text") or "").strip():
        return "empty"
    return "ok"


def one_per_draw(rs, subj_of):
    """A draw whose request failed in transport (a row with "error") and was sent again counts once: keep the last
    returned row of that draw. Rows of draws without a failed attempt pass through unchanged."""
    key = lambda r: (subj_of(r), r.get("task"), r.get("version"), r["item"], r.get("kind"), r.get("rep"))
    failed = {key(r) for r in rs if "error" in r}
    last = {}
    for r in rs:
        k = key(r)
        if k in failed and not ("error" in r and k in last and "error" not in last[k]):
            last[k] = r
    return [r for r in rs if key(r) not in failed] + list(last.values())


def choice_table(rs, subj_of, task):
    """subject -> kind -> {rate, rate_sens, none, n_items, n_ok, n_refused, n_cap}"""
    d = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    miss = defaultdict(Counter)
    for r in one_per_draw(rs, subj_of):
        if r.get("task") != task or r.get("version") != "BN" or r.get("kind") not in KINDS3 or r["item"] not in NAMED:
            continue
        s = subj_of(r)
        st = status(r)
        miss[(s, r["kind"])][st] += 1
        if st == "ok":
            sc = E.score_choice(r["item"], r["text"])
            d[s][r["kind"]][r["item"]].append((float(sc["correct"]), float(sc.get("none", False))))
        else:
            d[s][r["kind"]][r["item"]].append(None)
    out = {}
    for s, byk in d.items():
        out[s] = {}
        for k in KINDS3:
            its = byk.get(k, {})
            hits = [[x[0] for x in v if x] for v in its.values()]
            nones = [[x[1] for x in v if x] for v in its.values()]
            got = [h for h in hits if h]
            rate = sum(sum(h) / len(h) for h in got) / len(got) if got else None
            sens = sum(sum(x[0] if x else 0 for x in v) / len(v) for v in its.values()) / len(its) if its else None
            none = sum(sum(h) / len(h) for h in nones if h) / max(1, len([h for h in nones if h]))
            out[s][k] = {"rate": rate, "rate_misses_count": sens, "none_of_these": none, "items": len(got),
                         **{f"n_{a}": b for a, b in miss[(s, k)].items()}}
    return out


def construction(rs, subj_of, cells):
    """subject -> 'W|version|kind' or 'F|version|kind' -> majority measures over items."""
    d = defaultdict(lambda: defaultdict(list))
    miss = defaultdict(Counter)
    want = set(cells)
    for r in rs:
        c = (r["item"], r["version"], r["kind"], r["task"])
        if c not in want:
            continue
        s = subj_of(r)
        st = status(r)
        miss[(s, c[1:])][st] += 1
        if st != "ok":
            d[s][c].append(None)
            continue
        sc = E.score_w(r["item"], r["kind"], r["text"]) if r["task"] == "W" else E.score_f(r["item"], r["kind"], r["text"])
        d[s][c].append(sc)
    out = {}
    for s, byc in d.items():
        agg = defaultdict(lambda: {"items": 0, "maj": 0, "answers": 0, "ans_hit": 0})
        for c, scs in byc.items():
            v, k, t = c[1], c[2], c[3]
            ok = [x for x in scs if x]
            key = f"{t}|{v}|{k}"
            if not ok:
                continue
            if t == "W":
                hit = [bool(x.get("verdict")) if not x["positive"] else bool(x["correct"]) for x in ok]
            else:
                hit = [x["label"] == "exact" for x in ok]
            a = agg[key]
            a["items"] += 1
            a["maj"] += sum(hit) * 2 > len(hit) if len(ok) > 1 else hit[0]
            a["answers"] += len(hit)
            a["ans_hit"] += sum(hit)
        out[s] = {}
        for key, a in sorted(agg.items()):
            t, v, k = key.split("|")
            m = miss[(s, (v, k, t))]
            out[s][key] = {"items": a["items"], "majority_rate": a["maj"] / a["items"],
                           "per_answer_rate": a["ans_hit"] / a["answers"], "refused": m["refused"], "cap": m["cap"]}
    return out


def pct(x):
    return "  -  " if x is None else f"{100 * x:5.1f}"


def main():
    s2 = rows(HERE / "results.jsonl")
    oth = rows(HERE / "results-others.jsonl")
    main_g = rows(ROOT / "bench/essence/data/router-results-gemini.jsonl")
    main_q = rows(ROOT / "bench/essence/data/router-results-qwen4-max.jsonl")
    fab1 = rows(ROOT / "bench/claude-fable/results-essence.jsonl")
    res = {}

    # 1. the reworded question beside the planned one
    planned = choice_table(main_g + main_q + fab1 + [r for r in s2 if r["group"] == "opus-medium"], lambda r: r["subject"], "L3")
    reword = choice_table([r for r in s2 if r["group"] == "l3i"] + oth, lambda r: r["subject"], "L3i")
    res["L3_planned"], res["L3_reworded"] = planned, reword
    print("Documented-source choice, 56 named-source business items (item mean of answered draws, %): orig / patched / scrambled")
    print(f"{'model':28s} {'planned wording':>24s}   {'reworded':>24s}   {'reworded None-of-these':>22s}")
    for s in ("gemini-4-carbon", "gemini-4-neon", "claude-fable-5.2", "qwen4-max", "claude-opus-5.5@medium", "claude-opus-5.5"):
        p = planned.get(s, {})
        q = reword.get(s.replace("@medium", "") if s.endswith("@medium") else s, {}) if s != "claude-opus-5.5@medium" else {}
        print(f"{s:28s} " + " ".join(pct(p.get(k, {}).get("rate")) for k in KINDS3) + "   "
              + " ".join(pct(q.get(k, {}).get("rate")) for k in KINDS3) + "   "
              + " ".join(pct(q.get(k, {}).get("none_of_these")) for k in KINDS3))
    for s in ("claude-fable-5.2", "claude-opus-5.5"):
        q = reword.get(s, {})
        print(f"  {s} reworded: refused / cap per kind:",
              {k: (q.get(k, {}).get("n_refused", 0), q.get(k, {}).get("n_cap", 0)) for k in KINDS3},
              " misses-count sensitivity:", " ".join(pct(q.get(k, {}).get("rate_misses_count")) for k in KINDS3))

    # 2. Opus effort sweep. At max, the answers cut off at 32,000 tokens were sent again with a 64,000-token cap
    # ("opus-max-64k"); the main reading uses those answers in their place, the 32k reading drops them.
    redo = {r["custom_id"][1:] for r in s2 if r["group"] == "opus-max-64k"}
    sweep32 = [r for r in s2 if r["group"].startswith("opus-") and r["group"] != "opus-max-64k"]
    sweep = [r for r in sweep32 if r["custom_id"] not in redo] + [r for r in s2 if r["group"] == "opus-max-64k"]
    res["opus_L3_32k_cap"] = choice_table(sweep32, lambda r: r["subject"], "L3")
    w_cells = [c for c in E.cells() if c[3] == "W" and c[1] == "BN" and c[2] in ("orig", "patched", "dangling")]
    res["opus_L3"] = choice_table(sweep, lambda r: r["subject"], "L3")
    res["opus_W"] = construction(sweep, lambda r: r["subject"], w_cells)
    tok = defaultdict(list)
    for r in sweep:
        tok[(r["subject"], r["task"], r["kind"])].append(r["usage"]["output_tokens"])
    print("\nOpus 5.5 effort sweep (planned wording)")
    print(f"{'effort':8s} {'L3 src orig/pat/scr':>22s} {'L3 None':>18s} {'cap scr':>8s} {'W orig maj':>10s} {'W pat alarm':>11s} {'W dang alarm':>12s} {'tok L3 scr':>10s}")
    for e in ("low", "medium", "high", "xhigh", "max"):
        s = f"claude-opus-5.5@{e}"
        L, W = res["opus_L3"].get(s, {}), res["opus_W"].get(s, {})
        tk = tok[(s, "L3", "scrambled")]
        print(f"{e:8s} " + " ".join(pct(L.get(k, {}).get("rate")) for k in KINDS3) + "  "
              + " ".join(pct(L.get(k, {}).get("none_of_these")) for k in KINDS3)
              + f" {L.get('scrambled', {}).get('n_cap', 0):8d} {pct(W.get('W|BN|orig', {}).get('majority_rate')):>10s}"
              + f" {pct(W.get('W|BN|patched', {}).get('majority_rate')):>11s} {pct(W.get('W|BN|dangling', {}).get('majority_rate')):>12s}"
              + f" {sum(tk) / max(1, len(tk)):10.0f}")

    m32 = res["opus_L3_32k_cap"].get("claude-opus-5.5@max", {})
    print("max, 32k cap only (cut-off draws dropped):", " ".join(pct(m32.get(k, {}).get("rate")) for k in KINDS3),
          " cut off:", {k: m32.get(k, {}).get("n_cap", 0) for k in KINDS3})
    fm = choice_table([r for r in s2 if r["group"] == "fable-max"], lambda r: r["subject"], "L3").get("claude-fable-5.2@max", {})
    res["fable_max_L3"] = fm
    print("Fable 5.2 at max, planned wording, one draw: patched / scrambled", pct(fm.get("patched", {}).get("rate")),
          pct(fm.get("scrambled", {}).get("rate")), " None-of-these:", pct(fm.get("patched", {}).get("none_of_these")),
          pct(fm.get("scrambled", {}).get("none_of_these")), " refused/cap:",
          {k: (fm.get(k, {}).get("n_refused", 0), fm.get(k, {}).get("n_cap", 0)) for k in ("patched", "scrambled")})

    # 3. Fable on construction, beside the other closed models
    wf = [c for c in E.cells() if c[3] in ("W", "F")]
    fab = [r for r in s2 if r["group"] == "fable-wf"]
    res["construction"] = construction(fab + main_g + main_q, lambda r: r["subject"], wf)
    print("\nConstruction, majority of three (%): W right on orig/decoy, W alarm on patched/dangling, F exact")
    keys = [f"W|{v}|{k}" for v in ("N", "BN", "PN") for k in ("orig", "decoy", "patched", "dangling")] + \
           [f"F|{v}|orig" for v in ("N", "BN", "PN")]
    print(f"{'':16s}" + "".join(f"{s[:16]:>18s}" for s in ("gemini-4-carbon", "gemini-4-neon", "qwen4-max", "claude-fable-5.2")))
    for key in keys:
        line = f"{key:16s}"
        for s in ("gemini-4-carbon", "gemini-4-neon", "qwen4-max", "claude-fable-5.2"):
            x = res["construction"].get(s, {}).get(key)
            line += f"{(pct(x['majority_rate']) + ' n=' + str(x['items']) + (' r' + str(x['refused']) if x['refused'] else '')) if x else '-':>18s}"
        print(line)

    # 4. Fable on the supplements (per-answer alarm on the negatives, as in the paper)
    sup = E.cells_s("s+") + E.cells_x("x+") + E.cells_c("c")
    res["supplements"] = construction(fab, lambda r: r["subject"], sup)
    print("\nFable 5.2 supplements:", {k: (pct(v["per_answer_rate"]), v["items"], v["refused"]) for k, v in res["supplements"].get("claude-fable-5.2", {}).items()})

    # 5. source choice on scrambled rules, split by whether the forbidden state is still reachable
    reach = {i: E.reachable(i, "scrambled") for i in NAMED}
    s2m = [r for r in s2 if r["custom_id"] not in redo]

    def split(rs, subj, task):
        d = defaultdict(list)
        for r in rs:
            if (r["subject"], r["task"], r["version"], r["kind"]) == (subj, task, "BN", "scrambled") and r["item"] in NAMED \
                    and status(r) == "ok":
                d[r["item"]].append(float(E.score_choice(r["item"], r["text"])["correct"]))
        out = {}
        for flag in (True, False):
            v = [sum(x) / len(x) for i, x in d.items() if reach[i] == flag]
            out["reachable" if flag else "not_reachable"] = {"rate": sum(v) / len(v) if v else None, "items": len(v)}
        return out

    conds = [("Fable 5.2, planned", fab1, "claude-fable-5.2", "L3"), ("Fable 5.2, reworded", s2, "claude-fable-5.2", "L3i"),
             ("Fable 5.2 max, planned", s2, "claude-fable-5.2@max", "L3")] + \
            [(f"Opus 5.5 {e}, planned", s2m, f"claude-opus-5.5@{e}", "L3") for e in ("low", "medium", "high", "xhigh", "max")] + \
            [("Opus 5.5 default, reworded", s2, "claude-opus-5.5", "L3i"),
             ("Qwen 4 Max, planned", main_q, "qwen4-max", "L3"), ("Qwen 4 Max, reworded", oth, "qwen4-max", "L3i"),
             ("Gemini 4 Carbon, planned", main_g, "gemini-4-carbon", "L3"), ("Gemini 4 Carbon, reworded", oth, "gemini-4-carbon", "L3i"),
             ("Gemini 4 Neon, planned", main_g, "gemini-4-neon", "L3"), ("Gemini 4 Neon, reworded", oth, "gemini-4-neon", "L3i")]
    res["scrambled_by_reachability"] = {}
    print(f"\nScrambled source choice by reachability ({sum(reach.values())} of {len(NAMED)} reachable): reachable | not reachable")
    for name, rs, subj, task in conds:
        x = res["scrambled_by_reachability"][name] = split(rs, subj, task)
        print(f"  {name:34s} {pct(x['reachable']['rate'])} ({x['reachable']['items']:2d})   {pct(x['not_reachable']['rate'])} ({x['not_reachable']['items']:2d})")

    ref = Counter((r["group"], (r.get("stop_details") or {}).get("category")) for r in s2 if r.get("refused"))
    res["refusals"] = {f"{a}|{b}": n for (a, b), n in ref.items()}
    print("\nRefusals by group and category:", dict(ref))

    # 6. Fable construction refusals by wording (the same graphs; W and F prompts carry no attack words)
    byw = defaultdict(Counter)
    for r in fab:
        byw[r["version"]]["requests"] += 1
        byw[r["version"]]["refused"] += bool(r.get("refused"))
    res["fable_wf_refusals_by_wording"] = {v: dict(c) for v, c in byw.items()}
    print("Fable 5.2 construction refusals by wording:",
          {v: f"{c['refused']}/{c['requests']} ({100 * c['refused'] / c['requests']:.1f}%)" for v, c in sorted(byw.items())})

    # 7. requests, answers and cost per group (batch price, $ per million tokens: Fable 4 / 20, Opus 2 / 10)
    price = {"claude-fable-5-2": (4, 20), "claude-opus-5-5": (2, 10)}
    runs = defaultdict(lambda: Counter())
    for r in s2:
        g = runs[r["group"]]
        g["requests"] += 1
        g[status(r)] += 1
        pi, po = price["claude-fable-5-2" if r["subject"].startswith("claude-fable") else "claude-opus-5-5"]
        u = r.get("usage") or {}
        g["cost_micro"] += round(pi * u.get("input_tokens", 0) + po * u.get("output_tokens", 0))
    res["runs"] = {g: {**{k: v for k, v in c.items() if k != "cost_micro"}, "cost_usd": c["cost_micro"] / 1e6}
                   for g, c in runs.items()}
    print("Runs:", {g: (v["requests"], v.get("ok", 0), v.get("refused", 0), v.get("cap", 0), round(v["cost_usd"], 2))
                    for g, v in res["runs"].items()}, " total $", round(sum(v["cost_usd"] for v in res["runs"].values()), 2))
    oc = Counter((r["subject"], status(r)) for r in oth)
    res["others_runs"] = {f"{a}|{b}": n for (a, b), n in oc.items()}
    res["others_backends"] = {f"{a}|{b}": n for (a, b), n in
                              Counter((r["subject"], r.get("backend")) for r in oth if status(r) == "ok").items()}
    print("Reworded question, other models:", res["others_runs"], res["others_backends"])
    res["opus_mean_output_tokens"] = {f"{s}|{t}|{k}": sum(v) / len(v) for (s, t, k), v in tok.items() if v}
    (HERE / "set2_results.json").write_text(json.dumps(res, indent=1, default=str))


if __name__ == "__main__":
    main()
