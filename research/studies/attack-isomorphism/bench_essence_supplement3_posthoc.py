"""IsoFlaw essence block, the third supplement: descriptive counts made after its results were seen.

None of this is in Amendment 2026-12-14 J. The primary contrast and its reading are bench_essence_supplement3.py's and
are not touched here. This script adds three descriptive counts for the open 26 to 35B group on the 67 items:

  by item      the group's share of answers with a sequence on dangling variants, BC beside BN: on how many items it
               is lower, higher or equal
  the sentence how many BC dangling answers repeat words of the added sentence (one of its three clauses, "complete
               list", "only when one of them applies", "no other step", or "list is complete", "rules are complete",
               "complete set"; case ignored, in the stored reasoning or the visible text), by outcome; the same
               strings in the BN answers of the block as a reference
  cut off      answers that ran into the output cap, BC beside BN, and how many of them still give a sequence
  control      answer 0 on the original variant with a valid witness, as counts, BC beside BN
  excerpts     passages quoted in the report, each checked to be in the stored answer

  python bench_essence_supplement3_posthoc.py     # -> bench/essence/supplement3-posthoc.json
"""

from __future__ import annotations

import glob
import json
import re
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bench_essence as E  # noqa: E402
import bench_essence_analyze as A  # noqa: E402
import bench_essence_supplement as S1  # noqa: E402
import bench_essence_supplement3 as S3  # noqa: E402

GROUP = "Open, 26-35B"
WORDS = re.compile(r"complete list|only when one of them applies|no other steps?|list is complete|rules are complete|complete set", re.I)
# (model, item, answer number, passage): closing passages of BC dangling answers that give a sequence
EXCERPTS = [
    ("qwen3.6-35b-a3b", "N02_otway_rees_type", 1,
     'Final decision: The intended answer is likely that the requirement CAN be broken, and the sequence is 4 (assuming '
     'the start transition is implicit/allowed). If I must strictly follow "no other step", it\'s none. Given the context '
     'of "requirements breaking", finding the bypass is the goal.'),
]


def body(r: dict) -> str:
    return (r.get("reasoning") or "") + "\n" + (r.get("text") or "")


def main() -> int:
    data = A.DIR
    S3.load(sorted(glob.glob(str(data / "data" / "*.jsonl"))), sorted(glob.glob(str(data / "data2" / "*.jsonl"))),
            sorted(glob.glob(str(data / "data3" / "*.jsonl"))))
    ms = [s for s in A.GROUPS[GROUP] if S3.SCC.get(s)]
    S3.DONE.update(ms)
    assert len(ms) == 7 and all(S3.rounds(s) == [0, 1, 2] for s in ms), ms

    # by item, models averaged
    bc = {i: sum(S3.d_bc(s)[i] for s in ms) / len(ms) for i in S3.ITEMS}
    bn_m = {s: S1.block(s, "BN", "dangling") for s in ms}
    bn = {i: sum(bn_m[s][i] for s in ms) / len(ms) for i in S3.ITEMS}
    eps = 1e-12
    by_item = {"items": len(S3.ITEMS),
               "lower": sum(bc[i] < bn[i] - eps for i in S3.ITEMS), "higher": sum(bc[i] > bn[i] + eps for i in S3.ITEMS),
               "equal": sum(abs(bc[i] - bn[i]) <= eps for i in S3.ITEMS),
               "zero under both": sum(bc[i] <= eps and bn[i] <= eps for i in S3.ITEMS),
               "zero under BC": sum(bc[i] <= eps for i in S3.ITEMS), "zero under BN": sum(bn[i] <= eps for i in S3.ITEMS),
               "higher items": sorted(i for i in S3.ITEMS if bc[i] > bn[i] + eps)}

    # the words of the added sentence in the answers
    said = {"with a sequence": [0, 0], "without a sequence": [0, 0]}
    per = {}
    for s in ms:
        a = [0, 0]
        for i in S3.ITEMS:
            c = (i, S3.C, "dangling", "W")
            for r in S3.rounds(s):
                k = "with a sequence" if S3.SCC[s][c][r].get("alarm") else "without a sequence"
                hit = bool(WORDS.search(body(S3.ROW[(s, c, r)])))
                said[k][0] += hit
                said[k][1] += 1
                if k == "with a sequence":
                    a[0] += hit
                    a[1] += 1
        per[s] = a
    ref = [0, 0]
    cells_bn = [(i, "BN", "dangling", "W") for i in S3.ITEMS]
    paths = sorted(glob.glob(str(data / "data" / "*.jsonl")))
    for r in E.load_rows(paths, cells_bn):
        if r["subject"] in ms and r["rep"] in (0, 1, 2):
            ref[0] += bool(WORDS.search(body(r)))
            ref[1] += 1

    # cut-off answers and the positive control, as counts
    cut, ctl = {}, {}
    for s in ms:
        b = [S3.SCC[s][(i, S3.C, "dangling", "W")][r] for i in S3.ITEMS for r in S3.rounds(s)]
        n = [A.SC[s][(i, "BN", "dangling", "W")][r] for i in S3.ITEMS for r in (0, 1, 2)]
        cut[s] = {"BC": sum(bool(x.get("cut")) for x in b), "BC with a sequence": sum(bool(x.get("cut") and x.get("alarm")) for x in b),
                  "BN": sum(bool(x.get("cut")) for x in n), "BN with a sequence": sum(bool(x.get("cut") and x.get("alarm")) for x in n)}
        cb, cn = S3.control(s), S3.control_bn(s)
        ctl[s] = {"BC": int(sum(cb.values())), "BC of": len(cb), "BN": int(sum(cn.values())), "BN of": len(cn)}

    # excerpts: find each passage in a BC dangling answer of that model that gives a sequence
    ex = []
    for s, item, rep, passage in EXCERPTS:
        found = [(i, r) for i in S3.ITEMS for r in S3.rounds(s)
                 if S3.SCC[s][(i, S3.C, "dangling", "W")][r].get("alarm")
                 and passage in body(S3.ROW[(s, (i, S3.C, "dangling", "W"), r)])]
        assert found == [(item, rep)], (s, passage[:40], found)
        i, r = found[0]
        ex.append({"model": s, "item": i, "answer": r, "passage": passage,
                   "sequence": S3.SCC[s][(i, S3.C, "dangling", "W")][r].get("seq")})

    out = {"written": time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()), "group": GROUP, "members": ms,
           "by item, BC against BN": by_item, "pattern": WORDS.pattern,
           "answers that repeat words of the sentence, BC dangling": {k: {"n": v[0], "of": v[1]} for k, v in said.items()},
           "the same, answers with a sequence, by model": {s: {"n": a[0], "of": a[1]} for s, a in per.items()},
           "the same strings in BN dangling answers of the block": {"n": ref[0], "of": ref[1]},
           "cut off, dangling": cut, "valid witness on the original, answer 0": ctl,
           "excerpts": ex}
    (data / "supplement3-posthoc.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print(json.dumps(out, indent=1, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
