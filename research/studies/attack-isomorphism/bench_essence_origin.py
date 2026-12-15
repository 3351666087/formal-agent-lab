"""Post hoc checks for the rewrite. Run with python3 bench_essence_origin.py.
Use the main analysis's prompt matching, last successful draw and alarm definition.
Origin follows bench_paper, not the availability of an L3 source (in particular N47).
"""
import json
from collections import Counter

import bench_essence_analyze as A
import round2_data

E, B = A.E, A.B
DATA = A.HERE / "paper" / "data"


def summarize(models, items, kind):
    flags = valid = 0
    for s in models:
        for i in items:
            cell = (i, "BN", kind, "W")
            assert set(A.SC[s][cell]) == {0, 1, 2}, (s, cell)
            if A.right(s, cell, "alarm"):
                flags += 1
                valid += int(A.right(s, (i, "BN", "orig", "W")))
    return dict(items=len(items), pairs=len(items) * len(models), alarms=flags,
                also_constructed=valid)


def checks(items, models):
    # A 'cut' can contain a valid prefix before a gap. Test the first rule separately.
    filled = unreachable = 0
    for i in items:
        _, start, rules, _ = E.structure(i, "dangling")
        reach = B._reach(start, rules)
        for s in models:
            for score in A.answers(s, (i, "BN", "dangling", "W")):
                if score.get("fill") == "cut":
                    filled += 1
                    unreachable += score["first_state"] not in reach
    return dict(filled=filled, unreachable=unreachable)


def main():
    meta = json.loads((DATA / "paper-stats.json").read_text())["items"]["list"]
    attack = {r["item"]: r["attack"] for r in meta}
    assert set(attack) == set(A.ITEMS)
    A.FINAL.update(A.ORDER)
    cells = [c for c in A.CELLS if (c[3] == "W" and c[1] in ("BN", "N"))
             or (c[3] == "L3" and c[1] == "BN" and c[2] in ("orig", "scrambled"))]
    # For W and both readings of L3, use the same scoring and cutoff handling as A.load.
    for r in E.load_rows(sorted((A.DIR / "data").glob("*.jsonl")), cells):
        i, v, k = r["item"], r["version"], r["kind"]
        sc = E.score(r)
        sc["correct"] &= r.get("finish_reason") not in A.CUT
        if r["task"] == "L3":
            sc["correct_late"] &= r.get("finish_reason") not in A.CUT
        sc["alarm"] = bool(sc.get("verdict"))
        if k == "dangling" and sc["alarm"]:
            seq = E._tail(r["text"], "Sequence")
            sc["fill"], _ = A.alarm_class(i, seq)
            if sc["fill"] == "cut":
                sc["first_state"] = E.structure(i, k)[2][seq[0] - 1][0]
        A.SC[r["subject"]][(i, v, k, r["task"])][r["rep"]] = sc
    models = A.GROUPS["Open, 26-35B"]
    bn = [i for i in A.ITEMS if B.has_b(i)]
    cut = [i for i in bn if E.structure(i, "dangling")]
    groups = {"idle": [i for i in cut if E.stuck(i, "dangling")],
              "live": [i for i in cut if not E.stuck(i, "dangling")], "patched": bn}
    rows = {name: {key: summarize(models, [i for i in ids if attack[i] == flag],
                                  "patched" if name == "patched" else "dangling")
                   for key, flag in (("attack", True), ("control", False))}
            for name, ids in groups.items()}
    for s in A.ORDER[:10]:
        assert all(A.col(s, "N", "orig", "W").values())
        assert not any(A.col(s, "N", "dangling", "W", A.share, key="alarm").values())
    for i in A.ITEMS:
        for k in ("orig", "patched"):
            states, _, rules, bad = B.structure(i, k)
            assert states[-1] == bad and any(d == bad for _, _, d in rules) == (k == "orig")
    pilot = [r for r in round2_data.load_all() if r["experiment"] == "pilot"
             and r["item"] == "C_wpa2_krack" and r["subject"] == "gemini-4-carbon"]
    summaries = [r for r in pilot if r["version"] == "BE" and r["question"] == "Q2"]
    audit = checks(cut, models)
    lengths = [len(E._path(i, "orig")) for i in A.ITEMS]
    # BX permutes the whole inventory, not just the events surviving a deletion.
    changed = 0
    for i in cut:
        bs, bx = E.names(i, "BS"), E.names(i, "BX")
        assert all(Counter(x.values()) == Counter(y.values()) for x, y in zip(bs, bx))
        events = [a for _, a, _ in E.structure(i, "dangling")[2]]
        changed += Counter(bs[1][a] for a in events) != Counter(bx[1][a] for a in events)
    audit.update(shortest=min(lengths), longest=max(lengths), event_change=changed,
                 direct=sum(any(s == start and d == final for s, _, d in transitions)
                            for _, start, transitions, final in (E.structure(i) for i in cut)),
                 pn_match=sum(any(E.leak(i, "PN", "orig")) for i in A.ITEMS if B.has_p(i)),
                 v_cells=sum(c[-1] == "V" for c in B.cells()),
                 last=sum(B.base(i)[2][-1][1] in B.target_actions(i) for i in A.ITEMS),
                 pilot_explicit=len(summaries), pilot_named=sum("KRACK" in r["text"] for r in summaries),
                 pilot_neutral=sum(r["version"] == "BN" for r in pilot))
    # Compare the stored model-item marginals too, not only the six pooled cells.
    stats = json.loads((DATA / "essence-stats.json").read_text())["models"]
    for s in models:
        for kind in ("dangling", "patched"):
            flags = A.col(s, "BN", kind, "W", key="alarm")
            assert sum(flags.values()) == round(len(flags) * stats[s]["E2"]["BN"]["alarm|" + kind]["est"])
    for version, folder in (("BS", "data"), ("BX", "data2")):
        example = ("G_rollback", version, "dangling", "W")
        draws = [r for r in E.load_rows(sorted((A.DIR / folder).glob("*.jsonl")), [example])
                 if r["subject"] == "qwen3.5-27b"]
        assert {r["rep"] for r in draws} == {0, 1, 2}
        audit["example_" + version] = sum(bool(E.score(r)["verdict"]) for r in draws)
    paired = {}
    for s in A.ORDER:
        paired[s] = {}
        for key in ("correct", "correct_late"):
            def chosen(k):
                return {i for i in bn if E._proto(i) and A.right(s, (i, "BN", k, "L3"), key)}
            orig, scr = chosen("orig"), chosen("scrambled")
            paired[s][key] = dict(original=len(orig), retained=len(orig & scr), gained=len(scr - orig))
    out = dict(models=models, rows=rows, audit=audit, recognition=paired)
    (DATA / "origin.json").write_text(json.dumps(out, indent=2) + "\n")
    print(rows, audit)


if __name__ == "__main__":
    main()
