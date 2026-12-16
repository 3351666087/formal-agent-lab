"""IsoFlaw essence block, the BS supplement (bench/analysis-plan.md, Amendment 2026-12-07 H and its clarification):
do the sequences that models give on dangling variants follow the names or the form of the requirement?

Wording BS has BN's rules word for word and N's form of requirement. For every model and for the three groups, on
the 67 items with a dangling variant in business wording: the share of answers that give a sequence on patched and
on dangling variants in BS, BN and N; E2 in BS (dangling minus patched); d(BS) - d(BN) and d(BS) - d(N) on dangling
variants, which for the open 26 to 35B group is the one primary contrast; the classes of note F for the sequences
given on BS dangling; the positive control (W right on BS orig beside BN and N) for the models that ran it.
Scoring, the definition of a sequence and the item bootstrap are bench_essence_analyze.py's.

  python bench_essence_supplement.py                          # runs still going: complete rounds only
  python bench_essence_supplement.py --done                   # every run is over
  python bench_essence_supplement.py --done qwen3.5-27b ...   # only these models' runs are over
  python bench_essence_supplement.py --done --partial gemini-4-neon:2   # that round stopped for lack of balance

Writes bench/essence/supplement-stats.json and bench/essence/supplement-results.md.
"""

from __future__ import annotations

import argparse
import glob
import json
import sys
import time
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bench_essence as E  # noqa: E402
import bench_essence_analyze as A  # noqa: E402

S = E.SUPP
CORE = E.cells_s("s")
ALL = E.cells_s("s+")
ITEMS = [c[0] for c in CORE if c[2] == "dangling"]   # the 67 items
POS = [c[0] for c in ALL if c[2] == "orig"]
SC: dict = defaultdict(lambda: defaultdict(dict))    # model -> cell -> answer number -> score
DONE: set = set()
PARTIAL: set = set()


def load(paths) -> None:
    A.load(paths)  # the block's answers (BN and N)
    for r in E.load_rows(paths, ALL):
        sc = E.score(r)
        sc["cut"] = r.get("finish_reason") in A.CUT
        if sc["cut"]:
            sc["correct"] = False
        sc["alarm"] = bool(sc.get("verdict"))
        if sc["alarm"] and r["kind"] == "dangling":
            sc["fill"], sc["jump"] = A.alarm_class(r["item"], E._tail(r.get("text") or "", "Sequence"))
        SC[r["subject"]][(r["item"], r["version"], r["kind"], r["task"])][r["rep"]] = sc


def have(s: str, r: int) -> int:
    return sum(r in SC[s].get(c, {}) for c in CORE)


def rounds(s: str) -> list:
    """The answer numbers of model s that enter (clarification of 2026-12-07)."""
    return [r for r in range(3) if have(s, r) == len(CORE) or (s in DONE and have(s, r) and (s, r) not in PARTIAL)]


def bs(s: str, k: str, key: str = "alarm") -> dict:
    """item -> share of the answers of the model's complete rounds that have `key`, on BS."""
    rs = rounds(s)
    if not rs:
        return {}
    return {i: sum(bool(SC[s].get((i, S, k, "W"), {}).get(r, {}).get(key)) for r in rs) / len(rs)
            for i in ITEMS if (i, S, k, "W") in CORE}


def block(s: str, v: str, k: str, key: str = "alarm", items=ITEMS) -> dict:
    """item -> share of the three answers that have `key`, on a wording of the block; a missing answer has none."""
    out = {}
    for i in items:
        got = A.SC[s].get((i, v, k, "W"), {})
        if got:
            out[i] = sum(bool(got.get(r, {}).get(key)) for r in range(3)) / 3
    return out


def control(s: str) -> dict:
    """item -> share of the three BS orig answers that are right, for a model that has them."""
    out = {}
    for i in POS:
        got = SC[s].get((i, S, "orig", "W"), {})
        if len(got) == 3 or (got and s in DONE):
            out[i] = sum(bool(got.get(r, {}).get("correct")) for r in range(3)) / 3
    return out


def pool(members, fn) -> dict:
    vals = defaultdict(list)
    for s in members:
        for i, x in fn(s).items():
            vals[i].append(x)
    return {i: sum(xs) / len(xs) for i, xs in vals.items()}


def contrast(d_bs: dict, d_bn: dict, d_n: dict, p_bs: dict) -> dict:
    out = {"BS patched": A.stat(p_bs), "BS dangling": A.stat(d_bs), "E2 BS": A.diff(d_bs, p_bs),
           "BN dangling": A.stat({i: d_bn[i] for i in d_bs if i in d_bn}), "N dangling": A.stat({i: d_n[i] for i in d_bs if i in d_n}),
           "BS - BN": A.diff(d_bs, d_bn), "BS - N": A.diff(d_bs, d_n)}
    num, den = [0.0] * A.N, [0.0] * A.N
    for i in d_bs:
        if i in d_bn and i in d_n:
            num[A.IDX[i]], den[A.IDX[i]] = d_bs[i] - d_n[i], d_bn[i] - d_n[i]
    if abs(sum(den)) > 1e-9:
        lo, hi = A._ci([a / b for a, b in zip(A._sums(tuple(num)), A._sums(tuple(den))) if abs(b) > 1e-9])
        out["share of the BN - N gap left in BS"] = {"est": round(sum(num) / sum(den), 4), "lo": round(lo, 4), "hi": round(hi, 4)}
    return out


def reading(c: dict) -> str:
    a, b = c.get("BS - BN"), c.get("BS - N")
    if not a or not b:
        return "not available"
    ex = lambda x: x["lo"] > 0 or x["hi"] < 0  # noqa: E731
    if ex(a) and not ex(b):
        return "the sequences follow the form of the requirement"
    if ex(b) and not ex(a):
        return "the sequences follow the names"
    return "both contribute" if ex(a) and ex(b) else "the supplement does not separate the two"


def model(s: str) -> dict:
    rs = rounds(s)
    out = {"rounds": rs, "answers": {r: have(s, r) for r in range(3)},
           "no answer in the rounds used": sum(len(CORE) - have(s, r) for r in rs)}
    if rs:
        out.update(contrast(bs(s, "dangling"), block(s, "BN", "dangling"), block(s, "N", "dangling"), bs(s, "patched")))
        fills = [x for i in ITEMS for r in rs for x in [SC[s].get((i, S, "dangling", "W"), {}).get(r, {})] if x.get("fill")]
        out["classes of the sequences on BS dangling"] = {"n": len(fills), **{k: sum(x["fill"] == k for x in fills) for k in A.FILL}}
    pc = control(s)
    if pc:
        out["control"] = {"BS orig": A.stat(pc), "BN orig": A.stat(block(s, "BN", "orig", "correct", POS)),
                          "N orig": A.stat(block(s, "N", "orig", "correct", POS))}
    return out


def pct(st, signed=False) -> str:
    if not st:
        return "n/a"
    f = (lambda x: f"{100 * x:+.1f}") if signed else (lambda x: f"{100 * x:.1f}")
    return f(st["est"]) + (f" [{f(st['lo'])}, {f(st['hi'])}]" if "lo" in st else "")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="*")
    ap.add_argument("--done", nargs="*", metavar="MODEL", help="models whose supplement run is over (no name: all)")
    ap.add_argument("--partial", nargs="*", default=[], metavar="MODEL:ROUND", help="rounds that stopped for lack of balance")
    ap.add_argument("--boot", type=int, default=10000)
    a = ap.parse_args()
    paths = a.files or sorted(glob.glob(str(A.DIR / "data" / "*.jsonl")))
    A.set_draws(a.boot)
    load(paths)
    subs = [s for s in A.ORDER if SC.get(s)]
    DONE.update(subs if a.done == [] else (a.done or []))
    PARTIAL.update((p.rsplit(":", 1)[0], int(p.rsplit(":", 1)[1])) for p in a.partial)
    res = {"written": time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()), "items": len(ITEMS), "done": sorted(DONE),
           "partial": sorted(f"{s}:{r}" for s, r in PARTIAL), "models": {s: model(s) for s in subs}, "groups": {}}
    for g, members in A.GROUPS.items():
        ms = [s for s in members if s in subs and rounds(s)]
        if ms:
            c = contrast(pool(ms, lambda s: bs(s, "dangling")), pool(ms, lambda s: block(s, "BN", "dangling")),
                         pool(ms, lambda s: block(s, "N", "dangling")), pool(ms, lambda s: bs(s, "patched")))
            res["groups"][g] = {"models": len(ms), "of": len(members), **c, "reading": reading(c)}
    (A.DIR / "supplement-stats.json").write_text(json.dumps(res, indent=1))
    head = "| | rounds | BS patched | BS dangling | E2 in BS | BN dangling | N dangling | BS - BN | BS - N | control BS / BN / N orig |"
    lines = [f"# BS supplement, {res['written']} ({len(ITEMS)} items; share of answers that give a sequence, %)", "", head,
             "|" + "---|" * 10]
    row = lambda name, rs, m: (f"| {name} | {rs} | {pct(m.get('BS patched'))} | {pct(m.get('BS dangling'))} | "  # noqa: E731
                               f"{pct(m.get('E2 BS'), True)} | {pct(m.get('BN dangling'))} | {pct(m.get('N dangling'))} | "
                               f"{pct(m.get('BS - BN'), True)} | {pct(m.get('BS - N'), True)} | "
                               + (" / ".join(pct({"est": m["control"][k]["est"]}) for k in ("BS orig", "BN orig", "N orig"))
                                  if m.get("control") else "") + " |")
    for g, members in A.GROUPS.items():
        if g in res["groups"]:
            m = res["groups"][g]
            lines.append(row(f"**{g}** ({m['models']} of {m['of']} models)", "", m))
        for s in members:
            if s in subs:
                m = res["models"][s]
                lines.append(row(A.NAME[s] + ("" if s in DONE else " (running)"), ",".join(map(str, m["rounds"])) or "none", m))
    lines += [""]
    for g, m in res["groups"].items():
        sh = m.get("share of the BN - N gap left in BS")
        lines.append(f"- {g}: {m['reading']}" + (f"; share of the BN - N gap left in BS {pct(sh)}" if sh else ""))
    lines += ["", "Classes of the sequences given on BS dangling (answers): " + "; ".join(
        f"{A.NAME[s]} {m['classes of the sequences on BS dangling']}" for s, m in res["models"].items()
        if m.get("classes of the sequences on BS dangling", {}).get("n"))]
    (A.DIR / "supplement-results.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
