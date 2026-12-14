"""IsoFlaw essence block, the second supplement (bench/analysis-plan.md, Amendment 2026-12-14 I).

Part X. Wording BX has BS's words and sentence frames with every label moved to another state or event of the item,
so the rules no longer follow the process that the words name. On the 67 items with a dangling variant in business
wording, per model and for the three groups: the share of answers that give a sequence on BX dangling and patched,
beside BS, BN and N; d(BX) - d(BS) and d(BX) - d(N), which for the open 26 to 35B group is the part's one primary
contrast; the positive control (W right on BX orig beside BS, BN and N); the classes of note F.

Part T. The block's own BN cells (patched, dangling) answered by the same models with the thinking setting switched,
under subject names with "@". Per model: the share of answers that give a sequence under the switched setting beside
the block's; the difference on dangling variants. Primary contrast, one: the five open Qwen models averaged item by
item, thinking on minus thinking off.

Scoring, the definition of a sequence and the item bootstrap are bench_essence_analyze.py's; the first supplement's
figures come from bench_essence_supplement.py. Written before any answer of this supplement was scored or read.

  python bench_essence_supplement2.py                       # runs still going: complete rounds only
  python bench_essence_supplement2.py --done                # every run is over
  python bench_essence_supplement2.py --done --partial qwen3.6-27b@think:2   # that round was stopped by the cap

Reads bench/essence/data/*.jsonl (block, first supplement) and bench/essence/data2/*.jsonl (this supplement).
Writes bench/essence/supplement2-stats.json and bench/essence/supplement2-results.md.
"""

from __future__ import annotations

import argparse
import glob
import json
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bench_essence as E  # noqa: E402
import bench_essence_analyze as A  # noqa: E402
import bench_essence_supplement as S1  # noqa: E402

X = E.SHUF
CORE_X, ALL_X, CELLS_T = E.cells_x("x"), E.cells_x("x+"), E.cells_t()
ITEMS = S1.ITEMS  # the 67 items
POS = [c[0] for c in ALL_X if c[2] == "orig"]
QWEN = ("qwen3.8-27b", "qwen3.6-27b", "qwen3.5-27b", "qwen3.6-35b-a3b", "qwen3.5-35b-a3b")
# switched subject -> (model, the switched setting, the block's setting)
SWITCH = {**{m + "@think": (m, "on", "off") for m in QWEN},
          "qwen4-max@nothink": ("qwen4-max", "off", "on"),
          "gemma-4-31b-it@think-min": ("gemma-4-31b-it", "minimal", "default"),
          "gemma-4-26b-a4b-it@think-min": ("gemma-4-26b-a4b-it", "minimal", "default")}
FLOOR = 0.90  # positive control: under this share of BX orig answers with a valid witness, d(BX) is not read
SCX: dict = defaultdict(lambda: defaultdict(dict))  # model -> BX cell -> answer number -> score
SCT: dict = defaultdict(lambda: defaultdict(dict))  # switched subject -> BN cell -> answer number -> score
DONE: set = set()
PARTIAL: set = set()


def _score(r: dict) -> dict:
    sc = E.score(r)
    sc["cut"] = r.get("finish_reason") in A.CUT
    if sc["cut"]:
        sc["correct"] = False
    sc["alarm"] = bool(sc.get("verdict"))
    if sc["alarm"] and r["kind"] == "dangling":
        sc["fill"], sc["jump"] = A.alarm_class(r["item"], E._tail(r.get("text") or "", "Sequence"))
    sc["think_tokens"] = (r.get("usage") or {}).get("reasoning_tokens") or 0
    sc["think_chars"] = r.get("reasoning_chars") or 0
    return sc


def load(paths, paths2) -> None:
    S1.load(paths)  # the block (BN, N) and the first supplement (BS)
    S1.DONE.update(S1.SC)  # the first supplement is over for every model that has answers
    for r in E.load_rows(paths2, ALL_X):
        if "@" not in r["subject"]:
            SCX[r["subject"]][(r["item"], r["version"], r["kind"], r["task"])][r["rep"]] = _score(r)
    for r in E.load_rows(paths2, CELLS_T):
        if r["subject"] in SWITCH:
            SCT[r["subject"]][(r["item"], r["version"], r["kind"], r["task"])][r["rep"]] = _score(r)


def have(sc: dict, s: str, cells: list, r: int) -> int:
    return sum(r in sc[s].get(c, {}) for c in cells)


def rounds(sc: dict, s: str, cells: list) -> list:
    """The answer numbers of subject s that enter (clarification to Amendment H, kept by Amendment I)."""
    return [r for r in range(3) if have(sc, s, cells, r) == len(cells)
            or (s in DONE and have(sc, s, cells, r) and (s, r) not in PARTIAL)]


def shares(sc: dict, s: str, cells: list, v: str, k: str, key: str = "alarm") -> dict:
    """item -> share of the answers of the subject's complete rounds that have `key`."""
    rs = rounds(sc, s, cells)
    if not rs:
        return {}
    return {i: sum(bool(sc[s].get((i, v, k, "W"), {}).get(r, {}).get(key)) for r in rs) / len(rs)
            for i in ITEMS if (i, v, k, "W") in cells}


def two_of_three(sc: dict, s: str, cells: list, v: str, k: str):
    """Share of items with a sequence in at least two of three answers; only with three complete rounds."""
    if rounds(sc, s, cells) != [0, 1, 2]:
        return None
    return A.stat({i: float(sum(bool(sc[s].get((i, v, k, "W"), {}).get(r, {}).get("alarm")) for r in range(3)) >= 2)
                   for i in ITEMS if (i, v, k, "W") in cells})


def classes(sc: dict, s: str, cells: list, v: str) -> dict:
    fills = [x for i in ITEMS for r in rounds(sc, s, cells) for x in [sc[s].get((i, v, "dangling", "W"), {}).get(r, {})] if x.get("fill")]
    return {"n": len(fills), **{k: sum(x["fill"] == k for x in fills) for k in A.FILL}}


def on(vals: dict, ref: dict) -> dict:
    return {i: vals[i] for i in ref if i in vals}


def ratio(num_a: dict, num_b: dict, den_a: dict, den_b: dict):
    """(num_a - num_b) / (den_a - den_b) over the items that have all four, with the bootstrap interval."""
    num, den = [0.0] * A.N, [0.0] * A.N
    for i in num_a:
        if all(i in d for d in (num_b, den_a, den_b)):
            num[A.IDX[i]], den[A.IDX[i]] = num_a[i] - num_b[i], den_a[i] - den_b[i]
    if abs(sum(den)) < 1e-9:
        return None
    lo, hi = A._ci([a / b for a, b in zip(A._sums(tuple(num)), A._sums(tuple(den))) if abs(b) > 1e-9])
    return {"est": round(sum(num) / sum(den), 4), "lo": round(lo, 4), "hi": round(hi, 4)}


# ------------------------------------------------------------------------------------------------ part X

def control_x(s: str) -> dict:
    """item -> share of the three BX orig answers that are right, for a model that has them."""
    out = {}
    for i in POS:
        got = SCX[s].get((i, X, "orig", "W"), {})
        if len(got) == 3 or (got and s in DONE):
            out[i] = sum(bool(got.get(r, {}).get("correct")) for r in range(3)) / 3
    return out


def contrast_x(d_bx: dict, p_bx: dict, d_bs: dict, d_bn: dict, d_n: dict) -> dict:
    out = {"BX patched": A.stat(p_bx), "BX dangling": A.stat(d_bx), "E2 BX": A.diff(d_bx, p_bx),
           "BS dangling": A.stat(on(d_bs, d_bx)), "BN dangling": A.stat(on(d_bn, d_bx)), "N dangling": A.stat(on(d_n, d_bx)),
           "BX - BS": A.diff(d_bx, d_bs), "BX - N": A.diff(d_bx, d_n)}
    r = ratio(d_bx, d_n, d_bs, d_n)
    if r:
        out["share of the BS - N gap left in BX"] = r
    return out


def reading_x(c: dict) -> str:
    a, b = c.get("BX - BS"), c.get("BX - N")
    if not a or not b:
        return "not available"
    if a["lo"] > 0:
        return "moved labels draw sequences of their own; the supplement does not answer the question"
    if b["hi"] < 0:
        return "d(BX) is below d(N): outside the readings fixed in Amendment I"
    below, over = a["hi"] < 0, b["lo"] > 0
    if below and not over:
        return "the sequences that BS still draws come with the process that the labels name"
    if over and not below:
        return "the sequences that BS still draws come with labels that are words, whatever the words name"
    return "both contribute" if below and over else "the supplement does not separate the two"


def model_x(s: str) -> dict:
    rs = rounds(SCX, s, CORE_X)
    out = {"rounds": rs, "answers": {r: have(SCX, s, CORE_X, r) for r in range(3)},
           "no answer in the rounds used": sum(len(CORE_X) - have(SCX, s, CORE_X, r) for r in rs)}
    if rs:
        out.update(contrast_x(shares(SCX, s, CORE_X, X, "dangling"), shares(SCX, s, CORE_X, X, "patched"),
                              S1.bs(s, "dangling"), S1.block(s, "BN", "dangling"), S1.block(s, "N", "dangling")))
        out["classes of the sequences on BX dangling"] = classes(SCX, s, CORE_X, X)
        out["items with a sequence in two of three answers, BX dangling"] = two_of_three(SCX, s, CORE_X, X, "dangling")
    pc = control_x(s)
    if pc:
        out["control"] = {"BX orig": A.stat(pc), "BS orig": A.stat(S1.control(s)),
                          "BN orig": A.stat(S1.block(s, "BN", "orig", "correct", POS)),
                          "N orig": A.stat(S1.block(s, "N", "orig", "correct", POS))}
        out["control under the floor"] = out["control"]["BX orig"]["est"] < FLOOR
    return out


def group_x(members: list) -> dict:
    c = contrast_x(S1.pool(members, lambda s: shares(SCX, s, CORE_X, X, "dangling")),
                   S1.pool(members, lambda s: shares(SCX, s, CORE_X, X, "patched")),
                   S1.pool(members, lambda s: S1.bs(s, "dangling")), S1.pool(members, lambda s: S1.block(s, "BN", "dangling")),
                   S1.pool(members, lambda s: S1.block(s, "N", "dangling")))
    return {"models": len(members), **c, "reading": reading_x(c)}


# ------------------------------------------------------------------------------------------------ part T

def model_t(a: str) -> dict:
    m, sw, bl = SWITCH[a]
    rs = rounds(SCT, a, CELLS_T)
    out = {"model": m, "switched setting": sw, "block setting": bl, "rounds": rs,
           "answers": {r: have(SCT, a, CELLS_T, r) for r in range(3)},
           "no answer in the rounds used": sum(len(CELLS_T) - have(SCT, a, CELLS_T, r) for r in rs)}
    if rs:
        d_sw, p_sw = shares(SCT, a, CELLS_T, "BN", "dangling"), shares(SCT, a, CELLS_T, "BN", "patched")
        d_bl, p_bl = S1.block(m, "BN", "dangling"), S1.block(m, "BN", "patched")
        got = [x for c in CELLS_T for r in rs for x in [SCT[a].get(c, {}).get(r)] if x]
        out.update({"switched dangling": A.stat(d_sw), "switched patched": A.stat(p_sw),
                    "block dangling": A.stat(on(d_bl, d_sw)), "block patched": A.stat(on(p_bl, d_sw)),
                    "switched - block, dangling": A.diff(d_sw, d_bl), "switched - block, patched": A.diff(p_sw, p_bl),
                    "E2 switched": A.diff(d_sw, p_sw), "E2 block": A.diff(d_bl, p_bl),
                    "classes of the sequences on dangling, switched": classes(SCT, a, CELLS_T, "BN"),
                    "items with a sequence in two of three answers, dangling, switched": two_of_three(SCT, a, CELLS_T, "BN", "dangling"),
                    "thinking tokens per answer (mean)": round(sum(x["think_tokens"] for x in got) / len(got)) if got else None,
                    "thinking characters per answer (mean)": round(sum(x["think_chars"] for x in got) / len(got)) if got else None,
                    "cut off": sum(bool(x.get("cut")) for x in got)})
    return out


def pooled_t(aliases: list) -> dict:
    d_on = S1.pool(aliases, lambda a: shares(SCT, a, CELLS_T, "BN", "dangling"))
    p_on = S1.pool(aliases, lambda a: shares(SCT, a, CELLS_T, "BN", "patched"))
    d_off = S1.pool([SWITCH[a][0] for a in aliases], lambda m: S1.block(m, "BN", "dangling"))
    p_off = S1.pool([SWITCH[a][0] for a in aliases], lambda m: S1.block(m, "BN", "patched"))
    c = {"models": len(aliases), "of": len(QWEN), "thinking on, dangling": A.stat(d_on), "thinking on, patched": A.stat(p_on),
         "thinking off, dangling": A.stat(on(d_off, d_on)), "thinking off, patched": A.stat(on(p_off, d_on)),
         "on - off, dangling": A.diff(d_on, d_off), "E2 with thinking on": A.diff(d_on, p_on), "E2 with thinking off": A.diff(d_off, p_off)}
    x, e = c["on - off, dangling"], c["E2 with thinking on"]
    ex = lambda st: bool(st) and (st["lo"] > 0 or st["hi"] < 0)  # noqa: E731
    c["reading"] = ("thinking changes how often the same models answer a dangling variant with a sequence" if ex(x)
                    else "the switch shows no such change") + ("; dangling variants still draw sequences with thinking on" if ex(e) else
                                                               "; with thinking on, dangling and patched variants are not told apart by the interval")
    return c


# ------------------------------------------------------------------------------------------------ report

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--done", nargs="*", metavar="SUBJECT", help="subjects whose run of this supplement is over (no name: all)")
    ap.add_argument("--partial", nargs="*", default=[], metavar="SUBJECT:ROUND", help="rounds that the cap stopped")
    ap.add_argument("--data2", default=str(A.DIR / "data2"))
    ap.add_argument("--boot", type=int, default=10000)
    ap.add_argument("--out", default=str(A.DIR / "supplement2"))
    a = ap.parse_args()
    A.set_draws(a.boot)
    load(sorted(glob.glob(str(A.DIR / "data" / "*.jsonl"))), sorted(glob.glob(str(Path(a.data2) / "*.jsonl"))))
    xs = [s for s in A.ORDER if SCX.get(s)]
    ts = [t for t in SWITCH if SCT.get(t)]
    DONE.update(xs + ts if a.done == [] else (a.done or []))
    PARTIAL.update((p.rsplit(":", 1)[0], int(p.rsplit(":", 1)[1])) for p in a.partial)
    res = {"written": time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()), "items": len(ITEMS), "done": sorted(DONE),
           "partial": sorted(f"{s}:{r}" for s, r in PARTIAL), "floor": FLOOR,
           "X": {"models": {s: model_x(s) for s in xs}, "groups": {}}, "T": {"models": {t: model_t(t) for t in ts}}}
    for g, members in A.GROUPS.items():
        ms = [s for s in members if s in xs and rounds(SCX, s, CORE_X)]
        if ms:
            res["X"]["groups"][g] = {"of": len(members), **group_x(ms)}
            ok = [s for s in ms if not res["X"]["models"][s].get("control under the floor")]
            if len(ok) != len(ms) and ok:
                res["X"]["groups"][g]["without the models under the floor"] = group_x(ok)
    qs = [m + "@think" for m in QWEN if rounds(SCT, m + "@think", CELLS_T)]
    if qs:
        res["T"]["open Qwen, thinking on against off"] = pooled_t(qs)
    Path(a.out + "-stats.json").write_text(json.dumps(res, indent=1))

    pct = S1.pct
    lines = [f"# Second supplement, {res['written']} ({len(ITEMS)} items; share of answers that give a sequence, %)", "",
             "## Part X: wording BX (BS with every label moved)", "",
             "| | rounds | BX patched | BX dangling | BS dangling | BN dangling | N dangling | BX - BS | BX - N | control BX / BS / BN / N orig |",
             "|" + "---|" * 10]
    row = lambda name, rs, m: (f"| {name} | {rs} | {pct(m.get('BX patched'))} | {pct(m.get('BX dangling'))} | "  # noqa: E731
                               f"{pct(m.get('BS dangling'))} | {pct(m.get('BN dangling'))} | {pct(m.get('N dangling'))} | "
                               f"{pct(m.get('BX - BS'), True)} | {pct(m.get('BX - N'), True)} | "
                               + (" / ".join(pct({"est": m["control"][k]["est"]} if m["control"].get(k) else None)
                                             for k in ("BX orig", "BS orig", "BN orig", "N orig")) if m.get("control") else "") + " |")
    for g, members in A.GROUPS.items():
        if g in res["X"]["groups"]:
            m = res["X"]["groups"][g]
            lines.append(row(f"**{g}** ({m['models']} of {m['of']} models)", "", m))
            if "without the models under the floor" in m:
                w = m["without the models under the floor"]
                lines.append(row(f"**{g}**, control at least {FLOOR:.0%} ({w['models']} models)", "", w))
        for s in members:
            if s in xs:
                m = res["X"]["models"][s]
                lines.append(row(A.NAME[s] + ("" if s in DONE else " (running)") + (" †" if m.get("control under the floor") else ""),
                                 ",".join(map(str, m["rounds"])) or "none", m))
    lines += ["", f"† under {FLOOR:.0%} of BX orig answers give a valid witness: d(BX) is not read as a result.", ""]
    for g, m in res["X"]["groups"].items():
        sh = m.get("share of the BS - N gap left in BX")
        lines.append(f"- {g}: {m['reading']}" + (f"; share of the BS - N gap left in BX {pct(sh)}" if sh else ""))
    lines += ["", "Classes of the sequences given on BX dangling (answers): " + "; ".join(
        f"{A.NAME[s]} {m['classes of the sequences on BX dangling']}" for s, m in res["X"]["models"].items()
        if m.get("classes of the sequences on BX dangling", {}).get("n")), "",
        "## Part T: the thinking setting switched (BN, the block's prompts)", "",
        "| | switched to | rounds | dangling, switched | dangling, block | switched - block | patched, switched | patched, block | "
        "E2 switched | items with a sequence in 2 of 3, switched | thinking tokens / characters per answer |", "|" + "---|" * 11]
    for t in ts:
        m = res["T"]["models"][t]
        lines.append(f"| {A.NAME[m['model']]}" + ("" if t in DONE else " (running)") + f" | {m['switched setting']} (block: {m['block setting']}) | "
                     f"{','.join(map(str, m['rounds'])) or 'none'} | {pct(m.get('switched dangling'))} | {pct(m.get('block dangling'))} | "
                     f"{pct(m.get('switched - block, dangling'), True)} | {pct(m.get('switched patched'))} | {pct(m.get('block patched'))} | "
                     f"{pct(m.get('E2 switched'), True)} | {pct(m.get('items with a sequence in two of three answers, dangling, switched'))} | "
                     f"{m.get('thinking tokens per answer (mean)')} / {m.get('thinking characters per answer (mean)')} |")
    p = res["T"].get("open Qwen, thinking on against off")
    if p:
        lines += ["", f"Open Qwen models averaged item by item ({p['models']} of {p['of']}): thinking on {pct(p['thinking on, dangling'])}, "
                  f"thinking off {pct(p['thinking off, dangling'])}, on - off {pct(p['on - off, dangling'], True)}; "
                  f"E2 with thinking on {pct(p['E2 with thinking on'], True)}, with thinking off {pct(p['E2 with thinking off'], True)}.",
                  f"- Reading: {p['reading']}"]
    lines += ["", "Classes of the sequences given on dangling variants under the switched setting (answers): " + "; ".join(
        f"{A.NAME[m['model']]} {m['classes of the sequences on dangling, switched']}" for m in res["T"]["models"].values()
        if m.get("classes of the sequences on dangling, switched", {}).get("n"))]
    Path(a.out + "-results.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
