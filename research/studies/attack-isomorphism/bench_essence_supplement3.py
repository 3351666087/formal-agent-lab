"""IsoFlaw essence block, the third supplement (bench/analysis-plan.md, Amendment 2026-12-14 J).

Wording BC is BN word for word with one sentence after the rules that says the list of rules is complete. On the 67
items with a dangling variant in business wording, per model and for the open 26 to 35B group (models averaged item by
item): d(BC), the share of answers that give a sequence on BC dangling, beside d(BN), d(BS), d(BX) and d(N) from the
answers in hand; the one primary contrast d(BC) - d(BN) with its reading; d(BC) / d(BN); the positive control (answer 0
of BC orig beside answer 0 of BN orig). Descriptive: for the BC dangling answers that still give a sequence, the labels
of the post hoc screen in bench_essence_locus.py; the model names the providers returned on the two dates.

Scoring, the definition of a sequence and the item bootstrap are bench_essence_analyze.py's. Written before any answer
of this supplement was scored or read.

  python bench_essence_supplement3.py                       # runs still going: complete rounds only
  python bench_essence_supplement3.py --done                # every run is over
  python bench_essence_supplement3.py --done --partial qwen3.6-27b:2   # that round was stopped by the cap

Reads bench/essence/data/*.jsonl, bench/essence/data2/*.jsonl and bench/essence/data3/*.jsonl (this supplement).
Writes bench/essence/supplement3-stats.json and bench/essence/supplement3-results.md.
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

C = E.COMP
CELLS = E.cells_c("c")
DANG = [c for c in CELLS if c[2] == "dangling"]
ORIG = [c for c in CELLS if c[2] == "orig"]
ITEMS = S1.ITEMS  # the 67 items
assert [c[0] for c in DANG] == ITEMS == [c[0] for c in ORIG]
FLOOR = 0.90  # positive control: under this share of BC orig answers with a valid witness, d(BC) is not read
ZERO = {i: 0.0 for i in ITEMS}
SCC: dict = defaultdict(lambda: defaultdict(dict))  # model -> BC cell -> answer number -> score
ROW: dict = {}                                       # (model, cell, answer number) -> the stored row
RET: dict = defaultdict(lambda: defaultdict(Counter))  # model -> "BC" / "BN" -> model name returned -> answers
DONE: set = set()
PARTIAL: set = set()


def load(paths, paths2, paths3) -> None:
    S2.load(paths, paths2)  # the block (BN, N), the first supplement (BS), the second (BX)
    S2.DONE.update(S2.SCX)
    for r in E.load_rows(paths3, CELLS):
        c = (r["item"], r["version"], r["kind"], r["task"])
        SCC[r["subject"]][c][r["rep"]] = S2._score(r)
        ROW[(r["subject"], c, r["rep"])] = r
        if r["kind"] == "dangling":
            RET[r["subject"]]["BC"][r.get("model_returned")] += 1
    bn = [(i, "BN", "dangling", "W") for i in ITEMS]
    for r in E.load_rows(paths, bn):
        RET[r["subject"]]["BN"][r.get("model_returned")] += 1


def have(s: str, cells: list, r: int) -> int:
    return sum(r in SCC[s].get(c, {}) for c in cells)


def rounds(s: str) -> list:
    """The answer numbers of the dangling cells that enter (the rule of Amendments H and I for incomplete rounds)."""
    return [r for r in range(3) if have(s, DANG, r) == len(DANG) or (s in DONE and have(s, DANG, r) and (s, r) not in PARTIAL)]


def d_bc(s: str) -> dict:
    """item -> share of the answers of the model's complete rounds that give a sequence on BC dangling."""
    rs = rounds(s)
    if not rs:
        return {}
    return {i: sum(bool(SCC[s].get((i, C, "dangling", "W"), {}).get(r, {}).get("alarm")) for r in rs) / len(rs) for i in ITEMS}


def control(s: str) -> dict:
    """item -> 1 if answer 0 on BC orig gives a valid witness, for the items that have that answer."""
    return {i: float(bool(SCC[s][(i, C, "orig", "W")][0].get("correct"))) for i in ITEMS if 0 in SCC[s].get((i, C, "orig", "W"), {})}


def control_bn(s: str) -> dict:
    """The same for answer 0 of BN orig in the block."""
    return {i: float(bool(A.SC[s][(i, "BN", "orig", "W")][0].get("correct"))) for i in ITEMS if 0 in A.SC[s].get((i, "BN", "orig", "W"), {})}


def contrast(d: dict, d_bn: dict, d_bs: dict, d_bx: dict, d_n: dict) -> dict:
    on = S2.on
    out = {"BC dangling": A.stat(d), "BN dangling": A.stat(on(d_bn, d)), "BS dangling": A.stat(on(d_bs, d)),
           "BX dangling": A.stat(on(d_bx, d)), "N dangling": A.stat(on(d_n, d)), "BC - BN": A.diff(d, d_bn)}
    r = S2.ratio(d, ZERO, d_bn, ZERO)
    if r:
        out["BC / BN"] = r
    return out


def reading(c: dict) -> str:
    a = c.get("BC - BN")
    if not a:
        return "not available"
    if a["hi"] < 0:
        return "saying that the list is complete lowers the share of sequences on dangling variants"
    if a["lo"] > 0:
        return "the sentence draws sequences of its own; the supplement does not answer the question"
    return "the sentence shows no change: as far as it can tell, the sequences do not depend on reading the list as incomplete"


def refs(s: str):
    return (S1.block(s, "BN", "dangling"), S1.bs(s, "dangling"),
            S2.shares(S2.SCX, s, S2.CORE_X, S2.X, "dangling"), S1.block(s, "N", "dangling"))


def screen(s: str, rs: list) -> dict:
    """Post hoc screen of bench_essence_locus.py on the BC dangling answers that give a sequence (descriptive)."""
    import bench_essence_locus as L
    out, lab = {"answers with a sequence": 0, "names the gap": 0, "assumption wording": 0, "failed": 0}, Counter()
    for i in ITEMS:
        for r in rs:
            c = (i, C, "dangling", "W")
            if not SCC[s].get(c, {}).get(r, {}).get("alarm"):
                continue
            row = ROW[(s, c, r)]
            rec = {"subject": s, "version": C, "kind": "dangling", "item": i, "rep": r, "sha": row["prompt_sha"],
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
    out = {"rounds": rs, "answers": {r: have(s, DANG, r) for r in range(3)}, "control answers": have(s, ORIG, 0),
           "no answer in the rounds used": sum(len(DANG) - have(s, DANG, r) for r in rs)}
    if rs:
        got = [SCC[s].get(c, {}).get(r) for c in DANG for r in rs]
        got = [x for x in got if x]
        out["sequences / answers, BC dangling"] = [sum(x["alarm"] for x in got), len(got)]
        out["cut off, BC dangling"] = sum(x["cut"] for x in got)
        bn = [A.SC[s].get((i, "BN", "dangling", "W"), {}).get(r) for i in ITEMS for r in range(3)]
        bn = [x for x in bn if x]
        out["sequences / answers, BN dangling (block)"] = [sum(bool(x.get("alarm")) for x in bn), len(bn)]
        out.update(contrast(d_bc(s), *refs(s)))
        out["screen"] = screen(s, rs)
    pc = control(s)
    if pc:
        out["control"] = {"BC orig, answer 0": A.stat(pc), "BN orig, answer 0": A.stat(S2.on(control_bn(s), pc)),
                          "BN orig, three answers": A.stat(S1.block(s, "BN", "orig", "correct", ITEMS))}
        out["control under the floor"] = out["control"]["BC orig, answer 0"]["est"] < FLOOR
    out["model returned"] = {k: dict(v) for k, v in RET[s].items()}
    return out


def group(members: list) -> dict:
    pool = S1.pool
    c = contrast(pool(members, d_bc), *(pool(members, lambda s, n=n: refs(s)[n]) for n in range(4)))
    return {"models": len(members), "members": list(members), **c, "reading": reading(c)}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--done", nargs="*", metavar="SUBJECT", help="subjects whose run of this supplement is over (no name: all)")
    ap.add_argument("--partial", nargs="*", default=[], metavar="SUBJECT:ROUND", help="rounds that the cap stopped")
    ap.add_argument("--data3", default=str(A.DIR / "data3"))
    ap.add_argument("--boot", type=int, default=10000)
    ap.add_argument("--out", default=str(A.DIR / "supplement3"))
    a = ap.parse_args()
    A.set_draws(a.boot)
    load(sorted(glob.glob(str(A.DIR / "data" / "*.jsonl"))), sorted(glob.glob(str(A.DIR / "data2" / "*.jsonl"))),
         sorted(glob.glob(str(Path(a.data3) / "*.jsonl"))))
    ms = [s for s in A.ORDER if SCC.get(s)]
    DONE.update(ms if a.done == [] else (a.done or []))
    PARTIAL.update((p.rsplit(":", 1)[0], int(p.rsplit(":", 1)[1])) for p in a.partial)
    res = {"written": time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()), "items": len(ITEMS), "done": sorted(DONE),
           "partial": sorted(f"{s}:{r}" for s, r in PARTIAL), "floor": FLOOR, "sentence": E.COMPLETE,
           "models": {s: model(s) for s in ms}, "groups": {}}
    sets = {**A.GROUPS, "The five open Qwen models": list(S2.QWEN)}
    for g, members in sets.items():
        got = [s for s in members if s in ms and rounds(s)]
        if got:
            res["groups"][g] = {"of": len(members), **group(got)}
            ok = [s for s in got if not res["models"][s].get("control under the floor")]
            if len(ok) != len(got) and ok:
                res["groups"][g]["without the models under the floor"] = group(ok)
    Path(a.out + "-stats.json").write_text(json.dumps(res, indent=1))

    pct = S1.pct
    lines = [f"# Third supplement, {res['written']} ({len(ITEMS)} items; share of answers that give a sequence, %)", "",
             f"Wording BC: BN with this sentence after the rules: \"{E.COMPLETE}\"", "",
             "| | rounds | sequences / answers, BC | BC dangling | BN dangling | BC - BN | BC / BN | BS dangling | BX dangling | "
             "N dangling | control: BC / BN orig, answer 0 |", "|" + "---|" * 11]

    def row(name, rs, m):
        n = m.get("sequences / answers, BC dangling")
        ctl = m.get("control")
        return (f"| {name} | {rs} | {f'{n[0]} / {n[1]}' if n else ''} | {pct(m.get('BC dangling'))} | {pct(m.get('BN dangling'))} | "
                f"{pct(m.get('BC - BN'), True)} | {pct(m.get('BC / BN'))} | {pct(m.get('BS dangling'))} | {pct(m.get('BX dangling'))} | "
                f"{pct(m.get('N dangling'))} | "
                + (" / ".join(pct({"est": ctl[k]["est"]}) for k in ("BC orig, answer 0", "BN orig, answer 0")) if ctl else "") + " |")
    for g, members in sets.items():
        if g in res["groups"]:
            m = res["groups"][g]
            lines.append(row(f"**{g}** ({m['models']} of {m['of']} models)", "", m))
            if "without the models under the floor" in m:
                w = m["without the models under the floor"]
                lines.append(row(f"**{g}**, control at least {FLOOR:.0%} ({w['models']} models)", "", w))
        if g in A.GROUPS:
            for s in members:
                if s in ms:
                    m = res["models"][s]
                    lines.append(row(A.NAME[s] + ("" if s in DONE else " (running)") + (" †" if m.get("control under the floor") else ""),
                                     ",".join(map(str, m["rounds"])) or "none", m))
    lines += ["", f"† under {FLOOR:.0%} of BC orig answers give a valid witness: d(BC) is not read as a result.", ""]
    lines += [f"- {g}: {m['reading']}" for g, m in res["groups"].items()]
    lines += ["", "## BC dangling answers that still give a sequence: the post hoc screen (descriptive)", "",
              "| | answers with a sequence | names the gap | assumption wording | labels |", "|---|---|---|---|---|"]
    for s in ms:
        x = res["models"][s].get("screen")
        if x:
            lines.append(f"| {A.NAME[s]} | {x['answers with a sequence']} | {x['names the gap']} | {x['assumption wording']} | "
                         f"{x['labels']}" + (f" (screen failed on {x['failed']})" if x["failed"] else "") + " |")
    lines += ["", "## Model names returned by the provider (answers)", ""]
    lines += [f"- {A.NAME[s]}: BC {res['models'][s]['model returned'].get('BC', {})}; BN (block) {res['models'][s]['model returned'].get('BN', {})}"
              for s in ms]
    Path(a.out + "-results.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
