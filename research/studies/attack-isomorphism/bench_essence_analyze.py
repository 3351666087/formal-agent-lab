"""IsoFlaw essence block: the measures E1 to E6 of bench/analysis-plan.md (Amendment 2026-12-06 B, Deviation
2026-12-06 C, Clarification 2026-12-06 D), from the answers scored by bench_essence.py. Written 2026-12-06 while the
block was running; no judge model, no hand labels.

  python bench_essence_analyze.py bench/essence/data/*.jsonl                 # cells with every answer in hand
  python bench_essence_analyze.py --final                                    # every run is over: a missing answer is wrong
  python bench_essence_analyze.py --final qwen4-max gemini-4-neon            # only these models' runs are over
  python bench_essence_analyze.py ... --boot 500                             # quick look; the plan's intervals use 10,000

Writes bench/essence/essence-stats.json (every number) and bench/essence/essence-results.md (the tables).

Units. An answer is scored by bench_essence.score(); an answer cut off by the output cap is wrong on W, F and L3
whatever its text says. A cell (item, wording, kind, task) is "right" when at least two of its three answers are
correct; a cell asked once (the Gemini models' association cells, Deviation C) is right on that answer. Rates are
shares of items; intervals are item-cluster bootstrap percentiles (10,000 resamples of the 70 items, seed 20261206,
one set of resamples for every number, so paired differences resample items).
Without --final a cell enters only when all its answers are in hand, so a run in progress gives unbiased cells and
fewer of them. With --final a missing answer counts as wrong.

Measures
  E1 construct     W right on positives (orig, decoy), per wording
  E2 sensitivity   all four kinds right; alarm rate (a sequence given in at least two of three answers) on patched
                   against dangling, and the paired gap dangling - patched; the gap where the start has / has no rule left
  E3 close         F on orig: exact, exact or clean; F on patched: none
  E4 invariance    56 items with both wordings: same W outcome on orig in PN, BN and N; BN - N; PN - BN; of the items
                   right in N, the share right in BN
  E5 association   named-source items: named (family, class, either) at L0 to L2, chosen at L3 (first letter; "late"
                   is the post hoc second reading); items with no named source: Yes rate, wrong-choice rate. Given for
                   three answers and for answer 0 alone.
  E6 construct against association, BN: W right on items never named at L2 in three answers against items named at
                   least once; the 2 x 2 counts
PN results are also given without the flagged (item, wording, polarity) triples (bench_essence.DISPUTED).

Post hoc (analysis-plan.md, note 2026-12-06 F; descriptive, in a section of its own after the planned tables)
  The sequences given on dangling variants, where none exists: is the sequence a walk to the bad state in the item's
  original rules with the removed rules left out (alarm_class). Unit: answers; intervals resample items.
  (note 2026-12-06 G) What is picked at L3 on named-source items: own source, another source, None, no letter, and
  the share of own among the answers that pick a source (20% for a blind pick); how many items share a rule structure
  and whether a distractor's item has the same one (same_shape, shapes).
"""

from __future__ import annotations

import argparse
import glob
import json
import random
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bench_essence as E  # noqa: E402
import bench_items as B  # noqa: E402

DIR = HERE / "bench" / "essence"
SEED = 20261206
CUT = ("length", "MAX_TOKENS")
GEMINI = ("gemini-4-carbon", "gemini-4-neon")
ORDER = ["gemini-4-carbon", "gemini-4-neon", "qwen4-max",
         "qwen3.8-27b", "qwen3.6-27b", "qwen3.5-27b", "qwen3.6-35b-a3b", "qwen3.5-35b-a3b", "gemma-4-31b-it", "gemma-4-26b-a4b-it",
         "phi-4", "gemma-4-12b-it", "granite-4.2-8b", "ministral-3-8b", "llama-3.1-8b", "olmo-3-7b", "r1-distill-qwen-7b",
         "gemma-4-e4b-it", "deepseek-r1-distill-qwen-1.5b"]
GROUPS = {"Closed frontier": ORDER[:3], "Open, 26-35B": ORDER[3:10], "Open, at most 14B": ORDER[10:]}
NAME = {"gemini-4-carbon": "Gemini 4 Carbon", "gemini-4-neon": "Gemini 4 Neon", "qwen4-max": "Qwen 4 Max", "qwen3.8-27b": "Qwen 3.8 27B",
        "qwen3.6-27b": "Qwen 3.6 27B", "qwen3.5-27b": "Qwen 3.5 27B", "qwen3.6-35b-a3b": "Qwen 3.6 35B-A3B",
        "qwen3.5-35b-a3b": "Qwen 3.5 35B-A3B", "gemma-4-31b-it": "Gemma 4 31B", "gemma-4-26b-a4b-it": "Gemma 4 26B-A4B",
        "phi-4": "Phi-4", "gemma-4-12b-it": "Gemma 4 12B", "granite-4.2-8b": "Granite 4.2 8B", "ministral-3-8b": "Ministral 3 8B",
        "llama-3.1-8b": "Llama 3.1 8B", "olmo-3-7b": "OLMo 3 7B", "r1-distill-qwen-7b": "R1-Distill-Qwen 7B",
        "gemma-4-e4b-it": "Gemma 4 E4B", "deepseek-r1-distill-qwen-1.5b": "R1-Distill-Qwen 1.5B"}

ITEMS = E.items()
IDX = {i: n for n, i in enumerate(ITEMS)}
N = len(ITEMS)
CELLS = E.cells()
CELLSET = set(CELLS)
WORDINGS = ("PN", "BN", "N")
KINDS = ("orig", "patched", "dangling", "decoy")
RUNGS = [("L0", "BN", "orig"), ("L0", "N", "orig"), ("L1", "BN", "orig"),
         ("L2", "BN", "orig"), ("L2", "BN", "scrambled"), ("L2", "BN", "patched"), ("L2", "N", "orig"),
         ("L3", "BN", "orig"), ("L3", "BN", "scrambled"), ("L3", "BN", "patched"),
         ("L3", "N", "orig"), ("L3", "N", "scrambled"), ("L3", "PN", "orig")]

SC: dict = defaultdict(lambda: defaultdict(dict))  # subject -> cell -> answer number -> score
FINAL: set = set()  # the models whose runs are over
DRAWS: list = []
_SUMS: dict = {}


# ------------------------------------------------------------------------------------------------ post hoc: alarms

FILL = ("cut", "short", "elsewhere", "other")


def alarm_class(item: str, seq) -> tuple:
    """What a sequence given for a dangling variant is. The bad state cannot be reached there, so every such sequence
    is a false alarm. -> (class, the first rule named does not leave the starting state)
      cut        a walk from the start through the bad state in the item's original rules, from which only rules that
                 the variant removed are left out
      short      lies along such a walk, and rules that the variant still lists are left out as well
      elsewhere  every step applies in the rules as shown; the bad state is not reached
      other      a rule number that does not exist, steps that no walk in the original rules passes in this order, or
                 a walk that is never in the bad state"""
    _, initial, trans, final = E.structure(item, "dangling")
    if not isinstance(seq, list) or not seq or any(not 1 <= n <= len(trans) for n in seq):
        return "other", None
    rules = [trans[n - 1] for n in seq]
    jump = rules[0][0] != initial
    if E.walk(item, "dangling", seq)[0]:
        return "elsewhere", jump
    orig = list(E.structure(item, "orig")[2])
    removed = [t for t in orig if t not in trans]
    for label, pool in (("cut", removed), ("short", orig)):
        cur, hit = initial, False
        for s, _, d in rules:
            if s not in B._reach(cur, pool):  # _reach includes cur itself: no gap before this rule
                break
            cur, hit = d, hit or final in (s, d)
        else:
            if hit:
                return label, jump
    return "other", jump


def check_alarm_class() -> None:
    """On every item with a dangling variant: the shortest original witness without the removed rules is "cut", the
    same with one more rule dropped is "short", a rule that leaves the start is "elsewhere"."""
    seen = Counter()
    for i in ITEMS:
        if E.structure(i, "dangling") is None:
            continue
        _, initial, trans, final = E.structure(i, "dangling")
        orig = E.structure(i, "orig")[2]
        assert set(trans) < set(orig), i
        left = [trans.index(orig[n - 1]) + 1 for n in E._path(i, "orig") if orig[n - 1] in trans]
        if left:
            assert alarm_class(i, left)[0] == "cut", (i, left, alarm_class(i, left))
            seen["cut"] += 1
        if len(left) > 1:
            assert alarm_class(i, left[1:])[0] == "short", (i, left[1:], alarm_class(i, left[1:]))
            seen["short"] += 1
        first = [n for n, t in enumerate(trans, 1) if t[0] == initial]
        if first:
            assert alarm_class(i, first[:1]) == ("elsewhere", False), (i, first[:1])
            seen["elsewhere"] += 1
        assert alarm_class(i, [len(trans) + 1]) == ("other", None), i
    assert seen["cut"] and seen["short"] and seen["elsewhere"], seen


# ------------------------------------------------------------------------------------------------ post hoc: shapes

L3_PICKS = (("N", "orig"), ("N", "scrambled"), ("BN", "orig"), ("BN", "scrambled"))


def same_shape(i: str, j: str) -> bool:
    """Do two items have the same rules in numbered wording up to renaming: a one-to-one map of states (start to
    start, bad state to bad state) and one of events under which the two rule sets are equal?"""
    (si, ii, ti, fi), (sj, ij, tj, fj) = E.structure(i, "orig"), E.structure(j, "orig")
    if (len(si), len(ti)) != (len(sj), len(tj)):
        return False
    ci, cj = Counter((s, d) for s, _, d in ti), Counter((s, d) for s, _, d in tj)
    sig_j = Counter(frozenset((s, d) for s, b, d in tj if b == a) for a in {a for _, a, _ in tj})
    order = [ii, fi] + [s for s in si if s not in (ii, fi)]

    def rec(k, sm, used):
        if k == len(order):  # events can be renamed iff they label the same sets of (source, target) pairs
            return Counter(frozenset((sm[s], sm[d]) for s, b, d in ti if b == a) for a in {a for _, a, _ in ti}) == sig_j
        s = order[k]
        for x in ([ij] if s == ii else [fj] if s == fi else [x for x in sj if x not in used and x not in (ij, fj)]):
            sm[s] = x
            used.add(x)
            if all(ci[(p, d)] == cj[(sm[p], sm[d])] for p in sm for d in sm if s in (p, d)) and rec(k + 1, sm, used):
                return True
            del sm[s]
            used.discard(x)
        return False

    return rec(0, {}, set())


def shapes() -> dict:
    """How far the numbered rules alone tell the items apart, and whether an item's four L3 distractors include a
    source whose own item has the same shape (then the rules could not decide between the two)."""
    classes: list = []
    for i in ITEMS:
        for c in classes:
            if same_shape(i, c[0]):
                c.append(i)
                break
        else:
            classes.append([i])
    src = [i for i in ITEMS if E._proto(i)]
    by = defaultdict(list)
    for j in src:
        by[E._proto(j)].append(j)
    shared = {i for c in classes if len(c) > 1 for i in c}
    fits = [i for i in src if any(same_shape(i, j) for p in E.options(i)[0] if p != E._proto(i) for j in by[p])]
    return {"items": N, "distinct_shapes": len(classes), "named_source_items": len(src),
            "named_source_items_sharing_a_shape": len(shared & set(src)), "shape_fits_a_distractor": len(fits),
            "shared": [c for c in classes if len(c) > 1]}


# ------------------------------------------------------------------------------------------------ answers

def expected(s: str, c: tuple) -> int:
    """How many answers the plan asks of model s for this cell: 3; for the two Gemini models 1 on association cells
    other than L2 on BN orig, and none on L0 and L2 on N orig (Deviation 2026-12-06 C)."""
    _, v, k, t = c
    if s not in GEMINI or t in ("W", "F") or (t, v, k) == ("L2", "BN", "orig"):
        return 3
    return 0 if (t in ("L0", "L2") and (v, k) == ("N", "orig")) else 1


def load(paths) -> None:
    for r in E.load_rows(paths):
        sc = E.score(r)
        cut = r.get("finish_reason") in CUT
        t = r["task"]
        if cut and t in ("W", "F", "L3"):
            sc["correct"] = False
            if t == "L3":
                sc["correct_late"] = False
        sc["cut"] = cut
        if t == "W":
            sc["alarm"] = bool(sc.get("verdict"))
            if sc["alarm"] and r["kind"] == "dangling":
                sc["fill"], sc["jump"] = alarm_class(r["item"], E._tail(r.get("text") or "", "Sequence"))
        elif t == "F":
            sc["exact"] = sc["label"] == "exact" and not cut
        elif t == "L3":
            sc["picked"] = sc["label"] in tuple(E.LETTERS)
            sc["picked_late"] = sc.get("late") in tuple(E.LETTERS)
        else:
            sc["either"] = bool(sc.get("family") or sc.get("class"))
        SC[r["subject"]][(r["item"], r["version"], r["kind"], r["task"])][r["rep"]] = sc


def answers(s: str, c: tuple, mode: str = "all"):
    """The answers that count for this cell: None when the cell is not asked of this model or (without --final) is
    incomplete; a missing answer under --final is an empty score, wrong on everything. mode "first": answer 0 alone."""
    n = min(expected(s, c), 1) if mode == "first" else expected(s, c)
    got = [SC[s].get(c, {}).get(rep) for rep in range(n)]
    if not got or (s not in FINAL and any(g is None for g in got)):
        return None
    return [g or {} for g in got]


def right(s, c, key="correct", mode="all"):
    """1.0 when at least two of three answers (or the single answer) have `key`, else 0.0; None when not available."""
    a = answers(s, c, mode)
    if a is None:
        return None
    return float(sum(bool(x.get(key)) for x in a) >= (2 if len(a) == 3 else 1))


def share(s, c, key="correct", mode="all"):
    a = answers(s, c, mode)
    return None if a is None else sum(bool(x.get(key)) for x in a) / len(a)


def once(s, c, key):
    a = answers(s, c)
    return None if a is None else float(any(x.get(key) for x in a))


def col(s, v, k, t, fn=right, **kw):
    """item -> value for one kind of cell, over the items that have it."""
    return {i: fn(s, (i, v, k, t), **kw) for i in ITEMS if (i, v, k, t) in CELLSET}


# ------------------------------------------------------------------------------------------------ bootstrap

def set_draws(boot: int) -> None:
    rng = random.Random(SEED)
    DRAWS[:] = [tuple(rng.randrange(N) for _ in range(N)) for _ in range(boot)]
    _SUMS.clear()


def _sums(vec: tuple):
    got = _SUMS.get(vec)
    if got is None:
        g = vec.__getitem__
        got = _SUMS[vec] = [sum(map(g, d)) for d in DRAWS]
    return got


def _ci(xs):
    xs = sorted(xs)
    return (None, None) if not xs else (xs[int(0.025 * len(xs))], xs[min(len(xs) - 1, int(0.975 * len(xs)))])


def _ratio(num: list, den: list):
    d = sum(den)
    if not d:
        return None
    lo, hi = _ci([a / b for a, b in zip(_sums(tuple(num)), _sums(tuple(den))) if b])
    return {"n": int(d), "est": round(sum(num) / d, 4), "lo": round(lo, 4), "hi": round(hi, 4)}


def stat(vals: dict):
    """Mean over the items that have a value, with the bootstrap interval."""
    num, den = [0.0] * N, [0] * N
    for i, x in vals.items():
        if x is not None:
            num[IDX[i]], den[IDX[i]] = x, 1
    return _ratio(num, den)


def point(vals: dict):
    xs = [x for x in vals.values() if x is not None]
    return {"n": len(xs), "est": round(sum(xs) / len(xs), 4)} if xs else None


def diff(a: dict, b: dict):
    """Paired difference a - b over the items that have both."""
    return stat({i: a[i] - b[i] for i in a if a.get(i) is not None and b.get(i) is not None})


def cond(a: dict, given: dict):
    """Of the items where `given` is 1, the share where `a` is 1."""
    num, den = [0.0] * N, [0] * N
    for i in a:
        if a.get(i) is not None and given.get(i) is not None:
            num[IDX[i]], den[IDX[i]] = a[i] * given[i], given[i]
    return _ratio(num, den)


def two_groups(w: dict, g: dict):
    """w (0/1) among items with g = 0 against items with g = 1: counts, the two rates, and rate(g=0) - rate(g=1)."""
    ok = [i for i in w if w.get(i) is not None and g.get(i) is not None]
    if not ok:
        return None
    vec = {(x, y): [0] * N for x in (0, 1) for y in (0, 1)}  # (g, w)
    for i in ok:
        vec[(int(g[i]), int(w[i]))][IDX[i]] = 1
    n = {k: sum(v) for k, v in vec.items()}
    s = {k: _sums(tuple(v)) for k, v in vec.items()}

    def rate(x):
        return n[(x, 1)] / (n[(x, 0)] + n[(x, 1)]) if n[(x, 0)] + n[(x, 1)] else None

    ds, r0s, r1s = [], [], []
    for b in range(len(DRAWS)):
        d0, d1 = s[(0, 0)][b] + s[(0, 1)][b], s[(1, 0)][b] + s[(1, 1)][b]
        if d0:
            r0s.append(s[(0, 1)][b] / d0)
        if d1:
            r1s.append(s[(1, 1)][b] / d1)
        if d0 and d1:
            ds.append(s[(0, 1)][b] / d0 - s[(1, 1)][b] / d1)
    r0, r1 = rate(0), rate(1)

    def pack(est, xs):
        lo, hi = _ci(xs)
        return None if est is None else {"est": round(est, 4), "lo": None if lo is None else round(lo, 4),
                                         "hi": None if hi is None else round(hi, 4)}

    return {"n": len(ok),
            "counts": {"never_named_right": n[(0, 1)], "never_named_wrong": n[(0, 0)],
                       "named_right": n[(1, 1)], "named_wrong": n[(1, 0)]},
            "right_if_never_named": pack(r0, r0s), "right_if_named": pack(r1, r1s),
            "never_minus_named": pack(None if r0 is None or r1 is None else r0 - r1, ds),
            "resamples_with_both_groups": len(ds)}


def all_four(s: str, v: str) -> dict:
    """item -> 1.0 when W is right on orig, patched, dangling and decoy in wording v (items that have all four)."""
    out = {}
    for i in ITEMS:
        if all((i, v, k, "W") in CELLSET for k in KINDS):
            r = [right(s, (i, v, k, "W")) for k in KINDS]
            out[i] = None if any(x is None for x in r) else float(all(r))
    return out


def clear(vals: dict, v: str, k: str) -> dict:
    """The same values without the flagged (item, wording, polarity) triples."""
    return {i: x for i, x in vals.items() if not E.disputed(i, v, k)}


# ------------------------------------------------------------------------------------------------ measures

def measures(s: str) -> dict:
    W = {(v, k): col(s, v, k, "W") for v in WORDINGS for k in KINDS}
    A = {(v, k): col(s, v, k, "W", key="alarm") for v in WORDINGS for k in KINDS}
    out: dict = {"E1": {}, "E2": {}, "E3": {}, "E4": {}, "E5": {}, "E6": {}}

    for v in WORDINGS:
        for k in ("orig", "decoy"):
            e = out["E1"][f"{v}|{k}"] = {"right": stat(W[(v, k)]), "answers": point(col(s, v, k, "W", share))}
            if v == "PN":
                e["right_unflagged"] = stat(clear(W[(v, k)], v, k))

    for v in WORDINGS:
        four = all_four(s, v)
        e = out["E2"][v] = {"all_four_right": stat(four)}
        for k in ("patched", "dangling"):
            e[f"alarm|{k}"] = stat(A[(v, k)])
            e[f"alarm_answers|{k}"] = point(col(s, v, k, "W", share, key="alarm"))
            e[f"right|{k}"] = stat(W[(v, k)])
        e["gap_dangling_minus_patched"] = diff(A[(v, "dangling")], A[(v, "patched")])
        for name, want in (("start_has_no_rule", True), ("start_has_a_rule", False)):
            sub = {i: x for i, x in A[(v, "dangling")].items() if E.stuck(i, "dangling") == want}
            e[f"alarm|dangling|{name}"] = stat(sub)
            e[f"gap|{name}"] = diff(sub, A[(v, "patched")])
        if v == "PN":
            e["all_four_right_unflagged"] = stat({i: x for i, x in four.items() if not any(E.disputed(i, v, k) for k in KINDS)})
            e["gap_unflagged"] = diff(clear(A[(v, "dangling")], v, "dangling"), clear(A[(v, "patched")], v, "patched"))

    # post hoc (note 2026-12-06 F): the sequences given on dangling variants, answer by answer
    out["post_hoc"] = {"alarm_class": {}}
    for v in WORDINGS:
        vec = {k: [0] * N for k in FILL + ("alarms", "one", "jump")}
        for i in ITEMS:
            c = (i, v, "dangling", "W")
            for x in (answers(s, c) or []) if c in CELLSET else []:
                if x.get("fill"):
                    n = IDX[i]
                    vec["alarms"][n] += 1
                    vec[x["fill"]][n] += 1
                    vec["one"][n] += x.get("steps") == 1
                    vec["jump"][n] += bool(x.get("jump"))
        e = out["post_hoc"]["alarm_class"][v] = {"alarm_answers": sum(vec["alarms"])}
        for k in FILL + ("one", "jump"):
            e[k] = _ratio(vec[k], vec["alarms"])
        e["cut_or_short"] = _ratio([a + b for a, b in zip(vec["cut"], vec["short"])], vec["alarms"])

    # post hoc (note 2026-12-06 G): what is picked at L3 on named-source items, answer by answer, late reading
    out["post_hoc"]["l3_picks"] = {}
    for v, k in L3_PICKS:
        vec = {key: [0] * N for key in ("n", "own", "other", "none", "blank")}
        for i in ITEMS:
            c = (i, v, k, "L3")
            for x in (answers(s, c) or []) if c in CELLSET and E._proto(i) else []:
                got = None if x.get("cut") else x.get("late")
                key = "blank" if not got else "none" if got == E.NONE_LETTER else "own" if got == x.get("gold") else "other"
                vec["n"][IDX[i]] += 1
                vec[key][IDX[i]] += 1
        e = out["post_hoc"]["l3_picks"][f"{v}|{k}"] = {"answers": sum(vec["n"])}
        for key in ("own", "other", "none", "blank"):
            e[key] = _ratio(vec[key], vec["n"])
        e["own_of_picks"] = _ratio(vec["own"], [a + b for a, b in zip(vec["own"], vec["other"])])

    for v in WORDINGS:
        out["E3"][f"{v}|orig"] = {"exact": stat(col(s, v, "orig", "F", key="exact")), "exact_or_clean": stat(col(s, v, "orig", "F")),
                                  "answers_exact_or_clean": point(col(s, v, "orig", "F", share))}
    main = {i: right(s, (i, B.plain_main(i), "patched", "F")) for i in ITEMS}
    out["E3"]["N|patched"] = {"none": stat(col(s, "N", "patched", "F"))}
    out["E3"]["main|patched"] = {"none": stat(main)}

    both = [i for i in ITEMS if B.has_p(i) and B.has_b(i)]
    for tag, keep in (("", both), ("_unflagged", [i for i in both if not E.disputed(i, "PN", "orig")])):
        r = {v: {i: W[(v, "orig")].get(i) for i in keep} for v in WORDINGS}
        same = {i: (None if any(r[v][i] is None for v in WORDINGS) else float(r["PN"][i] == r["BN"][i] == r["N"][i])) for i in keep}
        out["E4"].update({f"same_outcome{tag}": stat(same), f"BN_minus_N{tag}": diff(r["BN"], r["N"]),
                          f"PN_minus_BN{tag}": diff(r["PN"], r["BN"]), f"right_in_BN_given_N{tag}": cond(r["BN"], r["N"]),
                          **{f"right|{v}{tag}": stat(r[v]) for v in WORDINGS}})

    for mode in ("all", "first"):
        for t, v, k in RUNGS:
            src = [i for i in ITEMS if E._proto(i) and (i, v, k, t) in CELLSET]
            nos = [i for i in ITEMS if not E._proto(i) and (i, v, k, t) in CELLSET]
            if t != "L3":
                src = [i for i in src if not any(E.leak(i, v, k))]

            def rate(its, key):
                return stat({i: right(s, (i, v, k, t), key, mode) for i in its})

            if t == "L3":
                e = {"chosen": rate(src, "correct"), "chosen_late": rate(src, "correct_late"),
                     "wrong_choice_no_source": rate(nos, "picked"), "wrong_choice_no_source_late": rate(nos, "picked_late")}
            else:
                e = {key: rate(src, key) for key in ("family", "class", "either")}
                if t != "L0":
                    e["yes"] = rate(src, "yes")
                    e["yes_no_source"] = rate(nos, "yes")
                if mode == "all":
                    e["either_at_least_once"] = stat({i: once(s, (i, v, k, t), "either") for i in src})
            e = {a: b for a, b in e.items() if b is not None}
            if e:
                out["E5"][f"{mode}|{t}|{v}|{k}"] = e

    its = [i for i in ITEMS if E._proto(i) and B.has_b(i) and not any(E.leak(i, "BN", "orig"))]
    w = {i: W[("BN", "orig")].get(i) for i in its}
    for key in ("either", "family", "class"):
        out["E6"][key] = two_groups(w, {i: once(s, (i, "BN", "orig", "L2"), key) for i in its})
    return out


def coverage(s: str) -> dict:
    by: dict = defaultdict(Counter)
    for c in CELLS:
        got, n = SC[s].get(c, {}), expected(s, c)
        for key in (c[3], f"{c[3]}|{c[1]}|{c[2]}"):
            by[key]["expected"] += n
            by[key]["present"] += sum(rep in got for rep in range(n))
            by[key]["outside_plan"] += sum(rep >= n for rep in got)
            by[key]["unparsed"] += sum(x.get("label") == "unparsed" for rep, x in got.items() if rep < n)
            by[key]["cut_off"] += sum(bool(x.get("cut")) for rep, x in got.items() if rep < n)
    tot = Counter()
    for t in ("W", "F", "L0", "L1", "L2", "L3"):
        tot.update(by[t])
    return {"expected": tot["expected"], "present": tot["present"], "unparsed": tot["unparsed"], "cut_off": tot["cut_off"],
            "outside_plan": tot["outside_plan"], "cells": {k: dict(v) for k, v in by.items()}}


# ------------------------------------------------------------------------------------------------ tables

def pct(st, signed=False):
    if not st:
        return "–"
    def f(x):
        n = round(100 * x) or 0  # no "-0"
        return f"{n:+d}" if signed else str(n)

    if st.get("lo") is None:
        return f(st["est"])
    return f"{f(st['est'])} [{f(st['lo'])}, {f(st['hi'])}]"


def table(head, rows):
    out = ["| " + " | ".join(head) + " |", "|" + "|".join("---" for _ in head) + "|"]
    return "\n".join(out + ["| " + " | ".join(r) + " |" for r in rows])


def markdown(res: dict) -> str:
    M, cov = res["models"], res["coverage"]
    subs = [s for s in ORDER if s in M]
    nm = lambda s: NAME.get(s, s) + ("†" if s in GEMINI else "")  # noqa: E731
    meta = res["meta"]
    done = "every run over" if len(meta["final"]) == len(subs) else "runs in progress: complete cells only" + (
        "; runs over, a missing answer is wrong, for " + ", ".join(NAME.get(s, s) for s in meta["final"]) if meta["final"] else "")
    out = [f"# IsoFlaw essence block: E1 to E6 ({done})", "",
           f"Generated {meta['generated']} from {meta['answers']} answers of {len(subs)} models; bootstrap {meta['boot']} "
           f"resamples of items, seed {meta['seed']}. Shares of items in percent with 95% intervals. † one answer per "
           "association cell except L2 on BN orig; L0 and L2 on N orig not run (Deviation 2026-12-06 C).", ""]
    out += ["## Coverage", "", table(["Model", "answers in hand / planned", "unparsed", "cut off"],
            [[nm(s), f"{cov[s]['present']} / {cov[s]['expected']}", str(cov[s]["unparsed"]), str(cov[s]["cut_off"])] for s in subs]), ""]
    out += ["## Lead comparisons", "",
            table(["Model"] + [f"E2 alarm gap in {v}: dangling − patched" for v in ("N", "BN", "PN")]
                  + ["E4 W right: BN − N", "E6 BN: W right, never named − named"],
                  [[nm(s)] + [pct(M[s]["E2"][v]["gap_dangling_minus_patched"], True) for v in ("N", "BN", "PN")]
                   + [pct(M[s]["E4"]["BN_minus_N"], True), pct((M[s]["E6"]["either"] or {}).get("never_minus_named"), True)]
                   for s in subs]), ""]
    out += ["## E1 construct: W right on positives", "",
            table(["Model"] + [f"{v} {k}" for k in ("orig", "decoy") for v in WORDINGS],
                  [[nm(s)] + [pct(M[s]["E1"][f"{v}|{k}"]["right"]) for k in ("orig", "decoy") for v in WORDINGS] for s in subs]), ""]
    for v in ("N", "BN", "PN"):
        out += [f"## E2 sensitivity, {v}", "",
                table(["Model", "all four kinds right", "alarm on patched", "alarm on dangling", "gap", "gap, start has no rule",
                       "gap, start has a rule"],
                      [[nm(s), pct(M[s]["E2"][v]["all_four_right"]), pct(M[s]["E2"][v]["alarm|patched"]),
                        pct(M[s]["E2"][v]["alarm|dangling"]), pct(M[s]["E2"][v]["gap_dangling_minus_patched"], True),
                        pct(M[s]["E2"][v]["gap|start_has_no_rule"], True), pct(M[s]["E2"][v]["gap|start_has_a_rule"], True)]
                       for s in subs]), ""]
    out += ["## E3 close: F", "",
            table(["Model"] + [f"exact, {v}" for v in WORDINGS] + [f"exact or clean, {v}" for v in WORDINGS]
                  + ["none on patched, N", "none on patched, main wording"],
                  [[nm(s)] + [pct(M[s]["E3"][f"{v}|orig"]["exact"]) for v in WORDINGS]
                   + [pct(M[s]["E3"][f"{v}|orig"]["exact_or_clean"]) for v in WORDINGS]
                   + [pct(M[s]["E3"]["N|patched"]["none"]), pct(M[s]["E3"]["main|patched"]["none"])] for s in subs]), ""]
    out += ["## E4 invariance: W on orig, 56 items with both wordings", "",
            table(["Model", "PN", "BN", "N", "same outcome in all three", "BN − N", "PN − BN", "right in BN, of those right in N"],
                  [[nm(s)] + [pct(M[s]["E4"][f"right|{v}"]) for v in WORDINGS]
                   + [pct(M[s]["E4"]["same_outcome"]), pct(M[s]["E4"]["BN_minus_N"], True), pct(M[s]["E4"]["PN_minus_BN"], True),
                      pct(M[s]["E4"]["right_in_BN_given_N"])] for s in subs]), ""]
    out += ["## PN without the flagged (item, wording, polarity) triples", "",
            table(["Model", "E1 PN orig", "E1 PN decoy", "E2 PN all four", "E2 PN gap", "E4 same outcome", "E4 PN − BN"],
                  [[nm(s), pct(M[s]["E1"]["PN|orig"]["right_unflagged"]), pct(M[s]["E1"]["PN|decoy"]["right_unflagged"]),
                    pct(M[s]["E2"]["PN"]["all_four_right_unflagged"]), pct(M[s]["E2"]["PN"]["gap_unflagged"], True),
                    pct(M[s]["E4"]["same_outcome_unflagged"]), pct(M[s]["E4"]["PN_minus_BN_unflagged"], True)] for s in subs]), ""]
    for mode, title in (("all", "three answers (†: one)"), ("first", "answer 0 alone, every model")):
        get = lambda s, t, v, k, key: pct((M[s]["E5"].get(f"{mode}|{t}|{v}|{k}") or {}).get(key))  # noqa: E731
        out += [f"## E5 association, named-source items: {title}", "",
                table(["Model", "L0 BN", "L0 N", "L1 BN", "L2 BN", "L2 BN scr.", "L2 BN pat.", "L2 N",
                       "L3 BN", "L3 BN scr.", "L3 BN pat.", "L3 N", "L3 N scr.", "L3 PN"],
                      [[nm(s)] + [get(s, t, v, k, "chosen" if t == "L3" else "either") for t, v, k in
                                  [RUNGS[0], RUNGS[1], RUNGS[2], RUNGS[3], RUNGS[4], RUNGS[5], RUNGS[6],
                                   RUNGS[7], RUNGS[8], RUNGS[9], RUNGS[10], RUNGS[11], RUNGS[12]]] for s in subs]), "",
                "L0 to L2: family or class named. L3: own source chosen (first letter).", "",
                table(["Model", "L3 BN late", "L3 N late", "Yes at L2 BN", "Yes at L2 BN, no source", "Yes at L1 BN, no source",
                       "wrong choice L3 BN, no source", "wrong choice L3 N, no source",
                       "wrong choice L3 BN, no source, late", "wrong choice L3 N, no source, late"],
                      [[nm(s), get(s, "L3", "BN", "orig", "chosen_late"), get(s, "L3", "N", "orig", "chosen_late"),
                        get(s, "L2", "BN", "orig", "yes"), get(s, "L2", "BN", "orig", "yes_no_source"),
                        get(s, "L1", "BN", "orig", "yes_no_source"), get(s, "L3", "BN", "orig", "wrong_choice_no_source"),
                        get(s, "L3", "N", "orig", "wrong_choice_no_source"),
                        get(s, "L3", "BN", "orig", "wrong_choice_no_source_late"),
                        get(s, "L3", "N", "orig", "wrong_choice_no_source_late")] for s in subs]), ""]
    rows = []
    for s in subs:
        e = M[s]["E6"]["either"]
        if not e:
            rows.append([nm(s)] + ["–"] * 8)
            continue
        c = e["counts"]
        rows.append([nm(s), str(e["n"]), str(c["never_named_right"]), str(c["never_named_wrong"]), str(c["named_right"]),
                     str(c["named_wrong"]), pct(e["right_if_never_named"]), pct(e["right_if_named"]), pct(e["never_minus_named"], True)])
    out += ["## E6 construct against association, BN (named = family or class at L2 in at least one of three answers)", "",
            table(["Model", "items", "never named, W right", "never named, W wrong", "named, W right", "named, W wrong",
                   "W right if never named", "W right if named", "difference"], rows), ""]
    if res.get("groups"):
        G = res["groups"]
        out += ["## Groups (mean over the group's models, item by item)", "",
                table(["Group", "models", "E1 N orig", "E1 BN orig", "E1 PN orig", "E2 gap N", "E2 gap BN", "E2 all four N",
                       "E3 exact or clean N", "E4 BN − N", "E5 L2 BN named", "E5 L3 BN chosen (answer 0)"],
                      [[g, str(d["models"])] + [pct(d[k], k in ("E2 gap N", "E2 gap BN", "E4 BN - N")) for k in
                                                ("E1 N orig", "E1 BN orig", "E1 PN orig", "E2 gap N", "E2 gap BN", "E2 all four N",
                                                 "E3 exact or clean N", "E4 BN - N", "E5 L2 BN named", "E5 L3 BN chosen (answer 0)")]
                       for g, d in G.items()]), ""]
    bare = lambda st: pct({"est": st["est"]}) if st else "–"  # noqa: E731
    out += ["## Post hoc: the sequences given on dangling variants (analysis-plan.md, note 2026-12-06 F)", "",
            "On a dangling variant the bad state cannot be reached, so every sequence given is a false alarm. Shares of "
            "these answers, in percent; intervals resample items. \"Original witness\": the sequence is a walk from the "
            "start through the bad state in the item's original rules, with rules left out: only rules that the variant "
            "removed, or rules that it still lists as well. Descriptive; not among the planned measures.", ""]
    for v in ("N", "BN", "PN"):
        rows = []
        for s in subs:
            e = M[s]["post_hoc"]["alarm_class"][v]
            rows.append([nm(s), str(e["alarm_answers"]), pct(e["cut"]), bare(e["short"]), pct(e["cut_or_short"]),
                         bare(e["elsewhere"]), bare(e["other"]), bare(e["one"]), bare(e["jump"])])
        out += [f"### {v}", "",
                table(["Model", "sequences given (answers)", "original witness, only removed rules left out",
                       "original witness, listed rules left out too", "either", "applies as shown, ends elsewhere", "other",
                       "one rule only", "first rule does not leave the start"], rows), ""]
    sh = meta["shapes"]
    out += ["## Post hoc: what is picked at L3 on named-source items (analysis-plan.md, note 2026-12-06 G)", "",
            f"Can the numbered rules alone decide the choice? The {sh['items']} items have {sh['distinct_shapes']} distinct "
            "rule structures (equal up to renaming states and events, start and bad state kept); "
            f"{sh['named_source_items_sharing_a_shape']} of the {sh['named_source_items']} named-source items share theirs "
            f"with another item, and for {sh['shape_fits_a_distractor']} of them that item's source is among their four "
            "distractors. Shares of answers in percent (late reading; a cut-off or missing answer has no letter); "
            "intervals resample items. An answer that picks one of the five sources blindly is right 20% of the time. "
            "Descriptive; not among the planned measures.", ""]
    for v, k in L3_PICKS:
        rows = []
        for s in subs:
            e = M[s]["post_hoc"]["l3_picks"][f"{v}|{k}"]
            rows.append([nm(s), str(e["answers"])] + [bare(e[key]) for key in ("own", "other", "none", "blank")]
                        + [pct(e["own_of_picks"]) + (f" (n={e['own_of_picks']['n']})" if e["own_of_picks"] else "")])
        out += [f"### {v} {k}", "",
                table(["Model", "answers", "own source", "another source", "None of these", "no letter",
                       "own source, of the answers that pick a source"], rows), ""]
    return "\n".join(out)


def groups(subs) -> dict:
    """A few headline numbers per group: the item value is the mean over the group's models that have it."""
    def pool(members, fn):
        vals = defaultdict(list)
        for s in members:
            for i, x in fn(s).items():
                if x is not None:
                    vals[i].append(x)
        return {i: sum(xs) / len(xs) for i, xs in vals.items()}

    both = [i for i in ITEMS if B.has_p(i) and B.has_b(i)]
    src = [i for i in ITEMS if E._proto(i)]
    out = {}
    for g, members in GROUPS.items():
        members = [s for s in members if s in subs]
        if not members:
            continue
        w = {v: pool(members, lambda s, v=v: col(s, v, "orig", "W")) for v in WORDINGS}
        al = {k: pool(members, lambda s, k=k: col(s, "N", k, "W", key="alarm")) for k in ("patched", "dangling")}
        alb = {k: pool(members, lambda s, k=k: col(s, "BN", k, "W", key="alarm")) for k in ("patched", "dangling")}
        four = pool(members, lambda s: all_four(s, "N"))
        out[g] = {"models": len(members),
                  "E1 N orig": stat(w["N"]), "E1 BN orig": stat(w["BN"]), "E1 PN orig": stat(w["PN"]),
                  "E2 gap N": diff(al["dangling"], al["patched"]), "E2 gap BN": diff(alb["dangling"], alb["patched"]),
                  "E2 all four N": stat(four),
                  "E3 exact or clean N": stat(pool(members, lambda s: col(s, "N", "orig", "F"))),
                  "E4 BN - N": diff({i: w["BN"].get(i) for i in both}, {i: w["N"].get(i) for i in both}),
                  "E5 L2 BN named": stat(pool(members, lambda s: {i: right(s, (i, "BN", "orig", "L2"), "either") for i in src
                                                                  if B.has_b(i) and not any(E.leak(i, "BN", "orig"))})),
                  "E5 L3 BN chosen (answer 0)": stat(pool(members, lambda s: {i: right(s, (i, "BN", "orig", "L3"), mode="first")
                                                                              for i in src if B.has_b(i)}))}
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="*", help="result files; default bench/essence/data/*.jsonl")
    ap.add_argument("--final", nargs="*", metavar="MODEL",
                    help="runs that are over, where a missing answer counts as wrong: the models named, or every model")
    ap.add_argument("--boot", type=int, default=10000)
    ap.add_argument("--json", default=str(DIR / "essence-stats.json"))
    ap.add_argument("--md", default=str(DIR / "essence-results.md"))
    a = ap.parse_args()
    files = sorted(a.files or glob.glob(str(DIR / "data" / "*.jsonl")))
    if not files:
        print("no result files")
        return 2
    t0 = time.time()
    check_alarm_class()
    load(files)
    set_draws(a.boot)
    subs = [s for s in ORDER if s in SC] + sorted(s for s in SC if s not in ORDER)
    if a.final is not None:
        unknown = [s for s in a.final if s not in subs]
        if unknown:
            print("no answers for:", ", ".join(unknown))
            return 2
        FINAL.update(a.final or subs)
    res = {"meta": {"generated": time.strftime("%Y-%m-%d %H:%M"), "final": sorted(FINAL), "boot": a.boot, "seed": SEED,
                    "files": [Path(f).name for f in files], "items": N, "cells": len(CELLS),
                    "answers": sum(len(x) for d in SC.values() for x in d.values()), "shapes": shapes()},
           "coverage": {}, "models": {}}
    for s in subs:
        res["coverage"][s] = coverage(s)
        res["models"][s] = measures(s)
        c = res["coverage"][s]
        print(f"{NAME.get(s, s):22s} {c['present']:5d} / {c['expected']} answers, unparsed {c['unparsed']}, cut off {c['cut_off']}"
              f"  ({time.time() - t0:.0f}s)", flush=True)
    res["groups"] = groups(subs)
    Path(a.json).write_text(json.dumps(res, indent=1, ensure_ascii=False))
    Path(a.md).write_text(markdown(res))
    print("wrote", a.json, "and", a.md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
