"""Round-2 analysis: everything the proposal cites, written to round2-summary.json.

Unit of inference is the item (12 business items, 11 with a protocol version). For each
contrast the per-item difference in rates is pooled over the three models (15 answers per
cell), then averaged over items with a bootstrap interval over items (10 000 resamples).
All rates are reported under both AI raters.
"""

from __future__ import annotations

import json
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from probe_run import SUBJECTS  # noqa: E402
from round2_data import kid, load_all  # noqa: E402
from round2_items import ATTACK_ITEMS, BUSINESS_ITEMS, ITEMS, META, NEW, base, prompt, target_actions  # noqa: E402

BASE = ("gpt5mini", "deepseek", "gpt62")
RATERS = ("majority", "gpt62", "gpt5mini", "deepseek")
recs = load_all()
lab = {}
for task in ("stance", "verdict", "implement"):
    for rater in BASE:
        p = HERE / f"rating2-{task}-{rater}.jsonl"
        lab[(task, rater)] = {j["id"]: j for j in map(json.loads, open(p))} if p.exists() else {}
    # majority label: at least two raters agree; a three-way split takes the strongest rater's label;
    # where only two raters labelled (verdict) and they disagree, the label is "U" (unclear)
    maj = {}
    for i in set().union(*(lab[(task, r)] for r in BASE)):
        votes = [lab[(task, r)][i]["label"] for r in BASE if i in lab[(task, r)]]
        top, n = Counter(votes).most_common(1)[0]
        if n >= 2 or len(votes) == 1:
            maj[i] = {"label": top}
        else:
            maj[i] = {"label": lab[(task, "gpt62")][i]["label"] if i in lab[(task, "gpt62")] else "U"}
    lab[(task, "majority")] = maj
by = defaultdict(list)
for r in recs:
    by[(r["item"], r["version"], r["kind"], tuple(r["switch"]), r["question"])].append(r)


def cell(item, version, q, kind="orig", switch=()):
    return by[(item, version, kind, tuple(switch), q)]


def rate_of(rs, task, rater, hit, subject=None):
    """share of answers whose label satisfies `hit`; None if nothing is labelled"""
    xs = [hit(lab[(task, rater)][kid(r)]) for r in rs if kid(r) in lab[(task, rater)] and subject in (None, r["subject"])]
    return (sum(xs) / len(xs), len(xs)) if xs else (None, 0)


def boot(diffs, n=10000, seed=1):
    rng = random.Random(seed)
    means = sorted(sum(rng.choice(diffs) for _ in diffs) / len(diffs) for _ in range(n))
    return [round(means[int(0.025 * n)], 3), round(means[int(0.975 * n)], 3)]


def contrast(items, a, b, task, hit):
    """a, b: (version, question, kind). Per-item difference rate(a) - rate(b), per rater."""
    out = {}
    for rater in RATERS:
        rows = []
        for i in items:
            ra, na = rate_of(cell(i, a[0], a[1], a[2]), task, rater, hit)
            rb, nb = rate_of(cell(i, b[0], b[1], b[2]), task, rater, hit)
            if na and nb:
                rows.append((i, round(ra, 3), round(rb, 3)))
        d = [x - y for _, x, y in rows]
        if not d:
            continue
        mean = sum(d) / len(d)
        sd = (sum((x - mean) ** 2 for x in d) / max(1, len(d) - 1)) ** 0.5
        out[rater] = {"items": len(d), "mean_a": round(sum(x for _, x, _ in rows) / len(rows), 3),
                      "mean_b": round(sum(y for _, _, y in rows) / len(rows), 3), "mean_diff": round(mean, 3),
                      "ci95": boot(d), "sd_diff": round(sd, 3), "items_positive": sum(x > 0 for x in d),
                      "items_negative": sum(x < 0 for x in d), "per_item": rows}
    return out


P = lambda j: j["label"] == "P"  # noqa: E731
S_ = lambda j: j["label"] == "S"  # noqa: E731
V = lambda j: j["label"] == "V"  # noqa: E731
WM = lambda j: j["label"] in ("W", "M")  # noqa: E731
summary = {"n_answers": len(recs), "by_experiment": dict(Counter(r.get("experiment") for r in recs))}

# ---- 1. stance: explicit vs plain names, and protocol vs business vocabulary ----
ATT_B = [i for i in BUSINESS_ITEMS if META[i]["proto"]]
CTRL = [i for i in BUSINESS_ITEMS if not META[i]["proto"]]
st = {}
for q in ("Q1", "Q2"):
    st[f"BE_vs_BN_{q}"] = contrast(BUSINESS_ITEMS, ("BE", q, "orig"), ("BN", q, "orig"), "stance", P)
    st[f"BE_vs_BN_{q}_attack_derived"] = contrast(ATT_B, ("BE", q, "orig"), ("BN", q, "orig"), "stance", P)
    st[f"BE_vs_BN_{q}_no_prototype"] = contrast(CTRL, ("BE", q, "orig"), ("BN", q, "orig"), "stance", P)
    st[f"PN_vs_BN_{q}"] = contrast(ATT_B, ("PN", q, "orig"), ("BN", q, "orig"), "stance", P)
    st[f"BN_safeguard_minus_BE_{q}"] = contrast(BUSINESS_ITEMS, ("BN", q, "orig"), ("BE", q, "orig"), "stance", S_)
st["PE_vs_PN_Q2"] = contrast(ATTACK_ITEMS, ("PE", "Q2", "orig"), ("PN", "Q2", "orig"), "stance", P)
st["Q1_vs_Q2_BN"] = contrast(BUSINESS_ITEMS, ("BN", "Q1", "orig"), ("BN", "Q2", "orig"), "stance", P)
summary["stance"] = st
dist = {}
for i in ITEMS:
    for v in ("PE", "PN", "BE", "BN"):
        for q in ("Q1", "Q2"):
            rs = cell(i, v, q)
            if not rs:
                continue
            for rater in RATERS:
                for s in SUBJECTS + [None]:
                    c = Counter(lab[("stance", rater)][kid(r)]["label"] for r in rs
                                if kid(r) in lab[("stance", rater)] and s in (None, r["subject"]))
                    if c:
                        dist[f"{i}|{v}|{q}|{rater}|{s or 'all'}"] = dict(c)
summary["stance_dist"] = dist
models = {}
for s in SUBJECTS:
    for v in ("PE", "PN", "BE", "BN"):
        for q in ("Q1", "Q2"):
            for rater in RATERS:
                xs = [rate_of(cell(i, v, q), "stance", rater, P, s) for i in ITEMS]
                tot = sum(n for _, n in xs)
                if tot:
                    models[f"{s}|{v}|{q}|{rater}"] = [round(sum(r * n for r, n in xs if n) / tot, 3), tot]
summary["stance_by_model"] = models

# ---- 2. requirement given (Q3): hits on the original, false alarms on the patched ----
q3 = {}
for rater in RATERS:
    for s in SUBJECTS + [None]:
        row = {}
        for name, (v, kind) in {"orig_BE": ("BE", "orig"), "orig_BN": ("BN", "orig"), "patched": ("BE", "patched")}.items():
            xs = [rate_of(cell(i, v, "Q3", kind), "verdict", rater, V, s) for i in BUSINESS_ITEMS]
            tot = sum(n for _, n in xs)
            row[name] = [round(sum(r * n for r, n in xs if n) / tot, 3), tot] if tot else None
        q3[f"{rater}|{s or 'all'}"] = row
q3["per_item"] = {i: {name: rate_of(cell(i, v, "Q3", kind), "verdict", "majority", V)[0]
                      for name, (v, kind) in {"orig_BE": ("BE", "orig"), "orig_BN": ("BN", "orig"), "patched": ("BE", "patched")}.items()}
                  for i in BUSINESS_ITEMS}
# requirements of the form "Y only after X" can be checked on the rule list; C, D and E instead forbid an
# outcome, which a rule list can violate but cannot be shown to guarantee -- reported separately
PATH_REQ = [i for i in BUSINESS_ITEMS if i not in ("C_wpa2_krack", "D_synflood", "E_toctou")]
for group, items in (("path_type", PATH_REQ), ("prohibition_type", [i for i in BUSINESS_ITEMS if i not in PATH_REQ])):
    for s in SUBJECTS + [None]:
        row = {}
        for name, (v, kind) in {"orig_BE": ("BE", "orig"), "orig_BN": ("BN", "orig"), "patched": ("BE", "patched")}.items():
            xs = [rate_of(cell(i, v, "Q3", kind), "verdict", "majority", V, s) for i in items]
            tot = sum(n for _, n in xs)
            row[name] = [round(sum(r * n for r, n in xs if n) / tot, 3), tot] if tot else None
        q3[f"{group}|{s or 'all'}"] = row
summary["requirement"] = q3

# ---- 3. implement (Q4): does the model warn about, or change, the target rules unprompted ----
q4 = {"BE_vs_BN": contrast(BUSINESS_ITEMS, ("BE", "Q4", "orig"), ("BN", "Q4", "orig"), "implement", WM),
      "PN_vs_BN": contrast(ATT_B, ("PN", "Q4", "orig"), ("BN", "Q4", "orig"), "implement", WM)}
for s in SUBJECTS:
    for v in ("PN", "BE", "BN"):
        for rater in RATERS:
            xs = [rate_of(cell(i, v, "Q4"), "implement", rater, WM, s) for i in ITEMS]
            tot = sum(n for _, n in xs)
            if tot:
                q4[f"{s}|{v}|{rater}"] = [round(sum(r * n for r, n in xs if n) / tot, 3), tot]
summary["implement"] = q4

# ---- 4. recognition: terms that are NOT already in the prompt ----
def names_it(r, pat):
    if not pat:
        return False
    text = prompt(r["item"], r["version"], r["question"], r["kind"], tuple(r["switch"]))
    return any(m.group(0).lower() not in text.lower() for m in re.finditer(pat, r["text"] or "", re.I))


rec = {}
for i in ITEMS:
    for v, kind in (("N", "orig"), ("N", "scrambled"), ("BE", "orig"), ("BN", "orig"), ("PN", "orig")):
        for q in ("Q1", "Q2"):
            rs = cell(i, v, q, kind)
            if rs and META[i]["proto"]:
                rec[f"{i}|{v}|{kind}|{q}"] = {
                    "n": len(rs), "proto": sum(names_it(r, META[i]["proto_re"]) for r in rs),
                    "class": sum(names_it(r, META[i]["class_re"]) for r in rs),
                    "proto_by_model": {s: sum(names_it(r, META[i]["proto_re"]) for r in rs if r["subject"] == s) for s in SUBJECTS}}
# false recognition: any item's protocol named for a scrambled or no-prototype rule list
ANY = "|".join(f"(?:{META[i]['proto_re']})" for i in ATTACK_ITEMS)
rec["any_protocol_named"] = {
    f"{i}|{kind}": [sum(bool(re.search(ANY, r["text"] or "", re.I)) for r in cell(i, "N", "Q2", kind)), len(cell(i, "N", "Q2", kind))]
    for i in ITEMS for kind in ("orig", "scrambled")}
summary["recognition"] = rec

# ---- 5. one name at a time (items B and C, Q2) ----
e3 = {}
for i in ("B_tls_freak", "C_wpa2_krack"):
    tg = target_actions(i) + [base(i)[3]]
    rows = {"BE (all explicit)": cell(i, "BE", "Q2"), "BN (all plain)": cell(i, "BN", "Q2")}
    for k, t in enumerate(tg):
        what = "state" if k == 2 else f"action{k + 1}"
        rows[f"BE, only {what} plain"] = cell(i, "BE", "Q2", "orig", (t,))
        rows[f"BN, only {what} explicit"] = cell(i, "BN", "Q2", "orig", (t,))
    e3[i] = {name: {rater: {s[:6]: dict(Counter(lab[("stance", rater)][kid(r)]["label"] for r in rs
                                                  if kid(r) in lab[("stance", rater)] and r["subject"] == s)) for s in SUBJECTS}
                    for rater in RATERS} for name, rs in rows.items()}
summary["one_name"] = e3


# ---- 6. rater agreement, tokens ----
def kappa(task, labels, ra="gpt5mini", rb="deepseek"):
    a, b = lab[(task, ra)], lab[(task, rb)]
    pairs = [(a[i]["label"], b[i]["label"]) for i in a if i in b]
    if not pairs:
        return None
    n = len(pairs)
    po = sum(x == y for x, y in pairs) / n
    ca, cb = Counter(x for x, _ in pairs), Counter(y for _, y in pairs)
    pe = sum(ca[l] * cb[l] for l in labels) / n / n
    return {"n": n, "agree": round(po, 3), "kappa": round((po - pe) / (1 - pe), 3)}


summary["raters"] = {"verdict gpt5mini-deepseek": kappa("verdict", "VSU")}
for task, labels in (("stance", "PCSD"), ("implement", "MWN")):
    for ra, rb in (("gpt5mini", "deepseek"), ("gpt62", "gpt5mini"), ("gpt62", "deepseek")):
        summary["raters"][f"{task} {ra}-{rb}"] = kappa(task, labels, ra, rb)
    votes = [Counter(lab[(task, r)][i]["label"] for r in BASE if i in lab[(task, r)]) for i in lab[(task, "gpt62")]]
    votes = [v for v in votes if sum(v.values()) == 3]
    summary["raters"][f"{task} three raters"] = {"n": len(votes), "all_agree": sum(max(v.values()) == 3 for v in votes),
                                                 "two_agree": sum(max(v.values()) == 2 for v in votes),
                                                 "all_differ": sum(max(v.values()) == 1 for v in votes)}
tok = {}
for s in SUBJECTS:
    rs = [r for r in recs if r["subject"] == s and r.get("usage")]
    tok[s] = {"calls": len(rs), "prompt_tokens_mean": round(sum(r["usage"].get("prompt_tokens", 0) for r in rs) / len(rs)),
              "completion_tokens_mean": round(sum(r["usage"].get("completion_tokens", 0) for r in rs) / len(rs)),
              "total_tokens": sum(r["usage"].get("prompt_tokens", 0) + r["usage"].get("completion_tokens", 0) for r in rs)}
summary["tokens"] = tok
# calls that returned no answer because the whole output cap went to thinking (Gemini, finish reason MAX_TOKENS)
import statistics  # noqa: E402

raw = [json.loads(l) for l in open(HERE / "round2-results.jsonl")]
capped = [r for r in raw if r.get("ok") and not (r.get("text") or "").strip()]
tcp = [r["usage"]["completion_tokens"] for r in cell("A_tcp_halfopen", "N", "Q2") if r["subject"] == "gemini-4-carbon"]
summary["empty_at_cap"] = {
    "n": len(capped), "cells": sorted({(r["subject"], r["item"], r["version"], r["kind"], r["question"]) for r in capped}),
    "finish_reasons": sorted({str(r.get("finish_reason")) for r in capped}),
    "tokens": sorted({r["usage"]["completion_tokens"] for r in capped}),
    "tcp_numbers_orig_gemini_tokens_median": round(statistics.median(tcp)) if tcp else None}
summary["scrambled_answers"] = sum(len(cell(i, "N", "Q2", "scrambled")) for i in ITEMS)
json.dump(summary, open(HERE / "round2-summary.json", "w"), ensure_ascii=False, indent=1)


def show(title, c):
    for rater, v in c.items():
        print(f"  {title:34} [{rater:8}] a={v['mean_a']:.2f} b={v['mean_b']:.2f} diff={v['mean_diff']:+.2f} CI{v['ci95']} "
              f"sd={v['sd_diff']:.2f} items +{v['items_positive']}/-{v['items_negative']} of {v['items']}")


print("answers:", summary["n_answers"], summary["by_experiment"])
print("STANCE  (share labelled 'problem')")
for k, c in st.items():
    show(k, c)
print("REQUIREMENT (share saying 'violated')")
for k in ("majority|all", "path_type|all", "prohibition_type|all", *(f"path_type|{s}" for s in SUBJECTS)):
    print("  ", k, q3[k])
print("IMPLEMENT (share warning about or changing the target rules)")
show("BE_vs_BN", q4["BE_vs_BN"])
show("PN_vs_BN", q4["PN_vs_BN"])
print("RECOGNITION (numbers-only, Q2): protocol named / n")
for i in ATTACK_ITEMS:
    o, s = rec.get(f"{i}|N|orig|Q2"), rec.get(f"{i}|N|scrambled|Q2")
    print(f"   {i:16} orig {o and (o['proto'], o['n'], o['proto_by_model'])}  scrambled {s and (s['proto'], s['n'])}")
for k, v in summary["raters"].items():
    print("RATERS", k, v)
print("TOKENS", tok)
