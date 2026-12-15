"""IsoFlaw essence block: the BN baseline of the third supplement drawn again (bench/analysis-plan.md, Amendment
2026-12-15 K).

BN' is W on BN dangling for the 67 items of Amendment J, three answers, drawn the same night as BC and with the block's
own prompts. Per model and for the open 26 to 35B group (models averaged item by item), d being the share of answers
that give a sequence:
  K1  d(BC) - d(BN'), the one primary contrast, with its reading, and d(BC) / d(BN');
  K2  d(BN') - d(BN), the same prompts on the two dates, with its reading;
  beside them the contrast of Amendment J, d(BC) - d(BN).
Descriptive: by item, on how many the group's share is lower, higher or equal under BC than under BN'; by cell (model
and item), how the number of sequences among three answers compares between BN' and BN; cut-off answers; the post hoc
screen of bench_essence_locus.py on the BN' answers that give a sequence; the model names returned.

Scoring, the definition of a sequence and the item bootstrap are bench_essence_analyze.py's; BC, BN and the rule for
incomplete rounds are bench_essence_supplement3.py's. Written before any answer of this draw was fetched, scored or
read.

  python bench_essence_supplement4.py                       # runs still going: complete rounds only
  python bench_essence_supplement4.py --done                # every run is over
  python bench_essence_supplement4.py --done --partial qwen3.6-27b:2   # that round was stopped by the cap

Reads bench/essence/data/, data2/, data3/ (as the third supplement does) and bench/essence/data4/*.jsonl (this draw).
Writes bench/essence/supplement4-stats.json and bench/essence/supplement4-results.md.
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
import bench_essence_supplement2 as S2  # noqa: E402
import bench_essence_supplement3 as S3  # noqa: E402

CELLS = E.cells_b()
ITEMS = S1.ITEMS  # the 67 items
assert [c[0] for c in CELLS] == ITEMS == S3.ITEMS
ZERO = {i: 0.0 for i in ITEMS}
NEW = "BN'"  # this draw, in the keys of the output
SCB: dict = defaultdict(lambda: defaultdict(dict))  # model -> BN cell -> answer number -> score (this draw)
ROW: dict = {}                                       # (model, cell, answer number) -> the stored row
RET: dict = defaultdict(Counter)                     # model -> model name returned -> answers (this draw)
TS: dict = defaultdict(list)                         # model -> time stamps of this draw's answers
DONE: set = set()
PARTIAL: set = set()


def load(paths, paths2, paths3, paths4) -> None:
    S3.load(paths, paths2, paths3)  # the block (BN, N), BS, BX, and BC
    for r in E.load_rows(paths4, CELLS):
        c = (r["item"], r["version"], r["kind"], r["task"])
        SCB[r["subject"]][c][r["rep"]] = S2._score(r)
        ROW[(r["subject"], c, r["rep"])] = r
        RET[r["subject"]][r.get("model_returned")] += 1
        TS[r["subject"]].append(r.get("ts") or "")


def have(s: str, r: int) -> int:
    return sum(r in SCB[s].get(c, {}) for c in CELLS)


def rounds(s: str) -> list:
    """The answer numbers that enter (the rule of Amendments H, I and J for incomplete rounds)."""
    return [r for r in range(3) if have(s, r) == len(CELLS) or (s in DONE and have(s, r) and (s, r) not in PARTIAL)]


def d_new(s: str) -> dict:
    """item -> share of the answers of the model's complete rounds that give a sequence on BN dangling, this draw."""
    rs = rounds(s)
    if not rs:
        return {}
    return {i: sum(bool(SCB[s].get((i, "BN", "dangling", "W"), {}).get(r, {}).get("alarm")) for r in rs) / len(rs) for i in ITEMS}


def d_old(s: str) -> dict:
    return S1.block(s, "BN", "dangling")


def contrast(d_bc: dict, d_n: dict, d_o: dict) -> dict:
    out = {"BC dangling": A.stat(d_bc), "BN' dangling": A.stat(d_n), "BN dangling": A.stat(S2.on(d_o, d_n)),
           "BC - BN'": A.diff(d_bc, d_n), "BN' - BN": A.diff(d_n, d_o), "BC - BN": A.diff(d_bc, d_o)}
    r = S2.ratio(d_bc, ZERO, d_n, ZERO)
    if r:
        out["BC / BN'"] = r
    return out


def reading_k1(c: dict) -> str:
    a = c.get("BC - BN'")
    if not a:
        return "not available"
    if a["hi"] < 0:
        return "the reading of Amendment J holds against a baseline drawn the same night"
    if a["lo"] > 0:
        return "against a baseline of the same night the sentence draws sequences of its own; the reading of Amendment J is withdrawn"
    return ("against a baseline of the same night the sentence shows no change; the difference of Amendment J cannot be "
            "told from a change between the dates, and its reading is withdrawn")


def reading_k2(c: dict) -> str:
    a = c.get("BN' - BN")
    if not a:
        return "not available"
    if a["lo"] <= 0 <= a["hi"]:
        return "this measure shows no change between the two dates"
    return ("the answers to identical prompts differ between the two dates; the size is a limit of every comparison "
            "that sets answers of different dates side by side")


def by_item(d_bc: dict, d_n: dict) -> dict:
    lo = sum(d_bc[i] < d_n[i] - 1e-9 for i in ITEMS)
    hi = sum(d_bc[i] > d_n[i] + 1e-9 for i in ITEMS)
    return {"lower under BC": lo, "higher under BC": hi, "equal": len(ITEMS) - lo - hi,
            "zero under both": sum(d_bc[i] < 1e-9 and d_n[i] < 1e-9 for i in ITEMS)}


def by_cell(s: str) -> dict:
    """Per item: the number of sequences among the three answers, this draw against the block (complete rounds only)."""
    if rounds(s) != [0, 1, 2]:
        return {}
    t, same, absdiff = Counter(), 0, 0
    for i in ITEMS:
        c = (i, "BN", "dangling", "W")
        n = sum(bool(SCB[s][c][r].get("alarm")) for r in range(3))
        o = sum(bool(A.SC[s].get(c, {}).get(r, {}).get("alarm")) for r in range(3))
        t[f"{o}->{n}"] += 1
        same += n == o
        absdiff += abs(n - o)
    return {"items with the same count": same, "sum of absolute differences in answers": absdiff, "old->new": dict(sorted(t.items()))}


def screen(s: str, rs: list) -> dict:
    """Post hoc screen of bench_essence_locus.py on this draw's answers that give a sequence (descriptive)."""
    import bench_essence_locus as L
    out, lab = {"answers with a sequence": 0, "names the gap": 0, "assumption wording": 0, "failed": 0}, Counter()
    for i in ITEMS:
        for r in rs:
            c = (i, "BN", "dangling", "W")
            if not SCB[s].get(c, {}).get(r, {}).get("alarm"):
                continue
            row = ROW[(s, c, r)]
            rec = {"subject": s, "version": "BN", "kind": "dangling", "item": i, "rep": r, "sha": row["prompt_sha"],
                   "text": row.get("text") or "", "reasoning": row.get("reasoning") or "",
                   "cut": row.get("finish_reason") in A.CUT, "score": "invalid", "out": "A"}
            out["answers with a sequence"] += 1
            try:
                x = L.locate(rec)
            except Exception:  # the screen is a reading aid; a failure there must not stop the analysis
                out["failed"] += 1
                continue
            lab[x["label"]] += 1
            out["names the gap"] += bool(x["gap"])
            out["assumption wording"] += bool(x["literal_assumption"])
    return {**out, "labels": dict(lab)}


def model(s: str) -> dict:
    rs = rounds(s)
    out = {"rounds": rs, "answers": {r: have(s, r) for r in range(3)},
           "no answer in the rounds used": sum(len(CELLS) - have(s, r) for r in rs)}
    if rs:
        got = [SCB[s].get(c, {}).get(r) for c in CELLS for r in rs]
        got = [x for x in got if x]
        out["sequences / answers, BN' dangling"] = [sum(x["alarm"] for x in got), len(got)]
        out["cut off, BN' dangling"] = [sum(x["cut"] for x in got), sum(x["cut"] and x["alarm"] for x in got)]
        old = [A.SC[s].get(c, {}).get(r) for c in CELLS for r in range(3)]
        old = [x for x in old if x]
        out["sequences / answers, BN dangling (block)"] = [sum(bool(x.get("alarm")) for x in old), len(old)]
        bc = [S3.SCC[s].get((i, S3.C, "dangling", "W"), {}).get(r) for i in ITEMS for r in S3.rounds(s)]
        bc = [x for x in bc if x]
        out["sequences / answers, BC dangling"] = [sum(x["alarm"] for x in bc), len(bc)]
        out.update(contrast(S3.d_bc(s), d_new(s), d_old(s)))
        out["by cell"] = by_cell(s)
        out["screen"] = screen(s, rs)
    out["model returned"] = {"BN'": dict(RET[s]), **{k: dict(v) for k, v in S3.RET[s].items()}}
    ts = sorted(t for t in TS[s] if t)
    out["time stamps"] = [ts[0], ts[-1]] if ts else []
    return out


def group(members: list) -> dict:
    pool = S1.pool
    d_bc, d_n, d_o = pool(members, S3.d_bc), pool(members, d_new), pool(members, d_old)
    c = contrast(d_bc, d_n, d_o)
    return {"models": len(members), "members": list(members), **c, "K1": reading_k1(c), "K2": reading_k2(c),
            "by item, BC against BN'": by_item(d_bc, d_n)}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--done", nargs="*", metavar="SUBJECT", help="subjects whose run of this draw is over (no name: all)")
    ap.add_argument("--partial", nargs="*", default=[], metavar="SUBJECT:ROUND", help="rounds that the cap stopped")
    ap.add_argument("--data4", default=str(A.DIR / "data4"))
    ap.add_argument("--boot", type=int, default=10000)
    ap.add_argument("--out", default=str(A.DIR / "supplement4"))
    a = ap.parse_args()
    A.set_draws(a.boot)
    load(sorted(glob.glob(str(A.DIR / "data" / "*.jsonl"))), sorted(glob.glob(str(A.DIR / "data2" / "*.jsonl"))),
         sorted(glob.glob(str(A.DIR / "data3" / "*.jsonl"))), sorted(glob.glob(str(Path(a.data4) / "*.jsonl"))))
    ms = [s for s in A.ORDER if SCB.get(s) and S3.SCC.get(s)]
    DONE.update(ms if a.done == [] else (a.done or []))
    PARTIAL.update((p.rsplit(":", 1)[0], int(p.rsplit(":", 1)[1])) for p in a.partial)
    res = {"written": time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()), "items": len(ITEMS), "done": sorted(DONE),
           "partial": sorted(f"{s}:{r}" for s, r in PARTIAL), "models": {s: model(s) for s in ms}, "groups": {}}
    sets = {"Open, 26-35B": A.GROUPS["Open, 26-35B"], "The five open Qwen models": list(S2.QWEN)}
    for g, members in sets.items():
        got = [s for s in members if s in ms and rounds(s) and S3.rounds(s)]
        if got:
            res["groups"][g] = {"of": len(members), **group(got)}
    Path(a.out + "-stats.json").write_text(json.dumps(res, indent=1))

    pct = S1.pct
    lines = [f"# The BN baseline drawn again, {res['written']} ({len(ITEMS)} items; share of answers that give a sequence, %)", "",
             "BN': W on BN dangling, three answers, drawn 2026-12-15 (Amendment K). BN: the block's answers of 2026-12-06/07. "
             "BC: the third supplement.", "",
             "| | rounds | sequences / answers: BC, BN', BN | BC | BN' | BN | K1: BC - BN' | BC / BN' | K2: BN' - BN | "
             "J: BC - BN |", "|" + "---|" * 10]

    def row(name, rs, m):
        n = [m.get(k) for k in ("sequences / answers, BC dangling", "sequences / answers, BN' dangling",
                                "sequences / answers, BN dangling (block)")]
        return (f"| {name} | {rs} | {'; '.join(f'{x[0]} / {x[1]}' for x in n if x)} | {pct(m.get('BC dangling'))} | "
                f"{pct(m.get(NEW + ' dangling'))} | {pct(m.get('BN dangling'))} | "
                f"{pct(m.get('BC - ' + NEW), True)} | {pct(m.get('BC / ' + NEW))} | "
                f"{pct(m.get(NEW + ' - BN'), True)} | {pct(m.get('BC - BN'), True)} |")
    for g, members in sets.items():
        if g in res["groups"]:
            m = res["groups"][g]
            lines.append(row(f"**{g}** ({m['models']} of {m['of']} models)", "", m))
    for s in ms:
        m = res["models"][s]
        lines.append(row(A.NAME[s] + ("" if s in DONE else " (running)"), ",".join(map(str, m["rounds"])) or "none", m))
    lines += [""]
    for g, m in res["groups"].items():
        lines += [f"- {g}, K1: {m['K1']}", f"- {g}, K2: {m['K2']}", f"- {g}, by item, BC against BN': {m['by item, BC against ' + NEW]}"]
    lines += ["", "## Per model: cut-off answers, the count of sequences per item on the two dates, the post hoc screen (descriptive)", "",
              "| | cut off under BN' (with a sequence) | items with the same count, BN' and BN | sum of absolute differences | "
              "BN' answers with a sequence | names the gap | assumption wording |", "|" + "---|" * 7]
    for s in ms:
        m = res["models"][s]
        if not m["rounds"]:
            continue
        cut, bc, x = m["cut off, BN' dangling"], m["by cell"], m["screen"]
        lines.append(f"| {A.NAME[s]} | {cut[0]} ({cut[1]}) | {bc.get('items with the same count', 'n/a')} | "
                     f"{bc.get('sum of absolute differences in answers', 'n/a')} | {x['answers with a sequence']} | {x['names the gap']} | "
                     f"{x['assumption wording']}" + (f" (screen failed on {x['failed']})" if x["failed"] else "") + " |")
    lines += ["", "## Model names returned by the provider (answers) and time stamps of this draw", ""]
    lines += [f"- {A.NAME[s]}: {res['models'][s]['model returned']}; {' to '.join(res['models'][s]['time stamps'])}" for s in ms]
    Path(a.out + "-results.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
