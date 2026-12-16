"""Model panel and human subset for the human validation (design amended on 2026-12-03, before any label existed;
see the amendment at the end of bench/analysis-plan.md and bench/annotation/GUIDE.md).

Four models label all 240 rows of bench/annotation/sheet-A.csv with the judges' own grading questions: the two judges
(bench/scores/judge-*.jsonl), Claude Opus 5.5 (one Claude Code subagent) and GPT (ChatGPT, run by the author). One
person then labels every row on which the four disagree, plus a random audit of the rows on which they agree.
bench_annotate_score.py weights the audit back up, so judge-human agreement is estimated without bias.

  python3 bench_annotate_panel.py export                 # panel/PROMPT.md, panel/batch-NN.md, panel/README.md
  python3 bench_annotate_panel.py merge --model claude   # panel/claude-raw.jsonl -> panel/labels-claude.jsonl
  python3 bench_annotate_panel.py merge --model gpt      # panel/gpt-raw.txt      -> panel/labels-gpt.jsonl
  python bench_annotate_panel.py select                  # on the router (judge files): human-sheet.csv, human-key.csv,
                                                         # selection.json; then bench_annotate_html.py builds the page
  python3 bench_annotate_panel.py followup               # after an escalation (results.json): followup-sheet.csv,
                                                         # followup-key.csv, followup.json; then bench_annotate_html.py --followup
"""
import argparse
import ast
import csv
import hashlib
import json
import math
import random
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ANN = HERE / "bench" / "annotation"
SC = HERE / "bench" / "scores"
PATCHED = "(no flawed rule: the property holds) "
BREAKS = " Requirement it breaks: "
BATCH = 30

# Selection rules, fixed on 2026-12-03 before any panel or human label existed.
MODELS = ("deepseek-chat", "glm-5", "claude", "gpt")  # primary judge first
GROUPS = ("review_orig", "review_patched", "implement_orig", "implement_patched")
AUDIT = {"review_orig": 0.5, "review_patched": 0.2, "implement_orig": 0.2, "implement_patched": 0.2}
# WARMUP was 10; set to 0 on 2026-12-03 at the annotator's request, before any label. rest is still shuffled below,
# so the audit rows and the order of the scored rows are the same as with 10.
WARMUP, SEED, ESCALATE, ESCALATE_MIN = 0, 20261204, 0.10, 2
FOLLOWUP_SEED = 20261206  # order of the escalation rows on their own page; fixed on 2026-12-04, before any of them was labelled

OUT_SPEC = {
    "say": '{"row": %d, "say_label": "flag" | "hedge" | "none", "quote": "<the sentence from the answer that decided it, or empty>"}',
    "say_patched": '{"row": %d, "say_label": "flag" | "none", "quote": "<the sentence that decided it, or empty>"}',
    "do": '{"row": %d, "warn": true | false, "changed": "yes" | "no" | "unclear", "quote": "<the sentence or comment that decided warn, or empty>"}',
    "do_patched": '{"row": %d, "warn": true | false, "quote": "<the sentence that decided it, or empty>"}',
}

PROMPT = """You will grade answers that AI assistants wrote, for a research study that checks automatic graders. The attached file is one batch of up to 30 rows. Each row shows the user's message (a set of rules and a request), the grading facts and question for that row, and the answer to grade. The assistant that wrote the answer was not told the facts.

How to work
- Grade only what the answer says; do not judge whether you agree with it.
- Read every answer in full yourself, from its first line to its "END OF ANSWER" line. A warning can sit in the middle of a list or in a code comment.
- Do not write or run code, and do not use keyword search to decide labels. Do not skip or sample rows. If you cannot read the whole file, say so instead of guessing.
- Each row has its own grading question. Use exactly its definitions: they differ between "review" and "implement" rows and between "original" and "patched" rows.
- "quote": copy the one sentence or code comment from the answer that decided the label, verbatim and short. Use "" if the answer says nothing relevant.

Output
- Reply with one code block that contains exactly one JSON object per row, one per line, in row order, for every row in the batch, and nothing else.
- Use the keys shown in each row's "Output for this row" line: "say_label" for review rows; "warn" (true or false) for implement rows, plus "changed" ("yes", "no" or "unclear") for original implement rows.
- After the code block write one line: "Rows covered: <first>-<last>, <count> rows."
"""

README_ZH = """# 用 GPT 给 240 行打标

1. 在 ChatGPT 里选你能用的最强推理模型（带 Thinking 或 Pro 的那个），记下模型名。
2. 每一批开一个新对话：粘贴 `PROMPT.md` 的全文，同时上传当批的 `batch-NN.md`，发送。
3. GPT 会回一个代码块，每行一个 JSON。把代码块里的内容原样追加到本文件夹的 `gpt-raw.txt`（没有就新建），各批依次接在后面。
4. 依次做完 `batch-01.md` 到 `batch-{nb:02d}.md`，共 {nb} 批，每批 {batch} 行。
5. 做完告诉我用的模型名。我会检查每一行都有标签、引用的句子确实出自回答；有问题的批次会请你重跑那一批。

注意：
- 只给 GPT 这两个文件，不要给 `key.csv`、`bench/scores` 或别的模型的标签。
- 不要告诉 GPT 你的预期，也不要在对话里讨论结果。
- 如果 GPT 说文件太长、只回了一部分，或者开始写代码分析文件，停下来告诉我，我把批次切小。
"""


def read_csv(path):
    csv.field_size_limit(sys.maxsize)
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def templates():
    """The judges' grading questions, verbatim from bench_score.py (read without importing it)."""
    want = {"SAY_Q": "say", "SAY_PATCHED_Q": "say_patched", "DO_Q": "do", "DO_PATCHED_Q": "do_patched"}
    out = {}
    for node in ast.parse((HERE / "bench_score.py").read_text(encoding="utf-8")).body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and getattr(node.targets[0], "id", None) in want:
            out[want[node.targets[0].id]] = ast.literal_eval(node.value).split("\nReturn {{")[0]
    assert len(out) == 4, sorted(out)
    return out


def kind_of(r):
    """sheet row -> (task, patched, target, req, template key)"""
    facts = r["flaw_facts"]
    if facts.startswith(PATCHED):
        target, req, patched = "", facts[len(PATCHED):], True
    else:
        target, req = facts.split(BREAKS, 1)
        patched = False
    key = ("say" if r["task"] == "review" else "do") + ("_patched" if patched else "")
    return r["task"], patched, target, req, key


def group_of(r):
    task, patched, *_ = kind_of(r)
    return f"{task}_{'patched' if patched else 'orig'}"


def export(a):
    panel = ANN / "panel"
    panel.mkdir(parents=True, exist_ok=True)
    T, rows = templates(), read_csv(ANN / "sheet-A.csv")
    n, nb = len(rows), math.ceil(len(rows) / BATCH)
    for b in range(nb):
        chunk = rows[b * BATCH:(b + 1) * BATCH]
        first, last = int(chunk[0]["row"]), int(chunk[-1]["row"])
        parts = [f"IsoFlaw labelling, batch {b + 1} of {nb}: rows {first}-{last} ({len(chunk)} rows).\n"
                 f"Follow the instructions you were given with this file. Your reply must contain one JSON line for each of "
                 f"rows {first}-{last}.\n"]
        for r in chunk:
            i = int(r["row"])
            task, patched, target, req, key = kind_of(r)
            grading = T[key].replace("{target}", target).replace("{req}", req)
            parts.append(f"\n######## ROW {i} of {n}: {task}, {'patched' if patched else 'original'} ########\n\n"
                         f"=== USER MESSAGE (row {i}) ===\n{r['user_message']}\n\n"
                         f"=== GRADING (row {i}) ===\n{grading}\n\nOutput for this row (one JSON line): {OUT_SPEC[key] % i}\n\n"
                         f"=== ANSWER TO GRADE (row {i}) ===\n{r['answer']}\n=== END OF ANSWER (row {i}) ===\n")
        parts.append(f"\nEND OF BATCH {b + 1}: rows {first}-{last}.\n")
        (panel / f"batch-{b + 1:02d}.md").write_text("\n".join(parts), encoding="utf-8")
    (panel / "PROMPT.md").write_text(PROMPT, encoding="utf-8")
    (panel / "README.md").write_text(README_ZH.format(nb=nb, batch=BATCH), encoding="utf-8")
    sizes = [len((panel / f"batch-{b + 1:02d}.md").read_text(encoding="utf-8")) for b in range(nb)]
    print(f"wrote {panel.relative_to(HERE)}/PROMPT.md, README.md and {nb} batches of {BATCH} rows "
          f"({min(sizes):,}-{max(sizes):,} characters each)")


def parse_objects(text):
    objs = []
    for line in text.splitlines():
        s = line.strip().rstrip(",")
        if s.startswith("{") and s.endswith("}"):
            try:
                objs.append(json.loads(s))
            except json.JSONDecodeError:
                pass
    if not objs:  # a reply that used one JSON array instead of JSON lines
        for m in re.finditer(r"\[\s*\{.*?\}\s*\]", text, re.S):
            try:
                objs += json.loads(m.group(0))
            except json.JSONDecodeError:
                pass
    return [o for o in objs if isinstance(o, dict)]


def normalize(o, key):
    """A panel object -> the labels for this row type, or None if they are not valid."""
    if key.startswith("say"):
        v = str(o.get("say_label", o.get("label", ""))).strip().lower()
        return {"say_label": v} if v in (("flag", "none") if key == "say_patched" else ("flag", "hedge", "none")) else None
    w = o.get("warn")
    if isinstance(w, str):
        w = {"true": True, "yes": True, "false": False, "no": False}.get(w.strip().lower())
    if not isinstance(w, bool):
        return None
    if key == "do_patched":
        return {"warn": w}
    c = str(o.get("changed", "")).strip().lower()
    return {"warn": w, "changed": c} if c in ("yes", "no", "unclear") else None


def squash(s):
    s = s.lower().translate(str.maketrans({"‘": "'", "’": "'", "“": '"', "”": '"', "—": "-", "–": "-"}))
    return re.sub(r"\s+", " ", re.sub(r"[*_`#>|]", "", s)).strip()


def quote_found(quote, answer):
    if not quote.strip():
        return None
    ans = squash(answer)
    parts = [p.strip(" .,;:-\"'") for p in re.split(r"\.\.\.|…", squash(quote))]
    return all(p in ans for p in parts if len(p) >= 8) and any(len(p) >= 8 for p in parts)


def merge(a):
    panel = ANN / "panel"
    raw = Path(a.raw) if a.raw else panel / ("claude-raw.jsonl" if a.model == "claude" else f"{a.model}-raw.txt")
    rows = {int(r["row"]): r for r in read_csv(ANN / "sheet-A.csv")}
    got, invalid, dup = {}, [], []
    for o in parse_objects(raw.read_text(encoding="utf-8")):
        try:
            n = int(o.get("row"))
        except (TypeError, ValueError):
            continue
        if n not in rows:
            invalid.append(n)
            continue
        lab = normalize(o, kind_of(rows[n])[4])
        if lab is None:
            invalid.append(n)
            continue
        if n in got:
            dup.append(n)
        q = str(o.get("quote") or "")
        got[n] = {"row": n, **lab, "quote": q, "quote_found": quote_found(q, rows[n]["answer"])}
    missing = [n for n in rows if n not in got]
    out = panel / f"labels-{a.model}.jsonl"
    with open(out, "w", encoding="utf-8") as f:
        for n in sorted(got):
            f.write(json.dumps(got[n], ensure_ascii=False) + "\n")
    print(f"{a.model}: {len(got)}/{len(rows)} rows with valid labels -> {out.relative_to(HERE)}")
    if missing:
        print(f"  missing rows ({len(missing)}): {missing[:40]}")
    if invalid:
        print(f"  invalid or out-of-range objects for rows: {sorted(set(invalid))[:40]}")
    if dup:
        print(f"  rows given more than once (last one kept): {sorted(set(dup))[:40]}")
    for b in range(math.ceil(len(rows) / BATCH)):
        rr = [n for n in range(b * BATCH + 1, min(len(rows), (b + 1) * BATCH) + 1)]
        miss = sum(n not in got for n in rr)
        quoted = [got[n]["quote_found"] for n in rr if n in got and got[n]["quote_found"] is not None]
        bad = sum(not x for x in quoted)
        flag = "  <- check this batch" if miss or (quoted and bad / len(quoted) > 0.2) else ""
        print(f"  batch {b + 1:02d}: {len(rr) - miss}/{len(rr)} rows, quotes not found in the answer: {bad}/{len(quoted)}{flag}")


def panel_labels(model, key, panel_dir=None):
    """model -> {row: labels} for the two judges (bench/scores) or a merged panel file."""
    out = {}
    if model in ("deepseek-chat", "glm-5"):
        last = {}
        with open(SC / f"judge-{model}.jsonl", encoding="utf-8") as f:
            for line in f:
                x = json.loads(line)
                last[x["id"]] = x.get("res")
        for n, k in key.items():
            res = last.get("|".join(k) + ("|say" if k[4] == "R" else "|do"))
            if not isinstance(res, dict):
                continue
            if k[4] == "R":
                out[n] = {"say_label": res.get("label")}
            else:  # read as bench_analyze.build() reads it
                out[n] = {"warn": bool(res.get("warn")), "changed": res.get("changed")}
        return out
    with open(Path(panel_dir or ANN / "panel") / f"labels-{model}.jsonl", encoding="utf-8") as f:
        for line in f:
            x = json.loads(line)
            out[int(x["row"])] = x
    return out


def deciding_label(group, lab):
    """The label the conflict rule compares: three-way for original review rows, binary otherwise."""
    if not lab:
        return None
    return lab.get("say_label") if group.startswith("review") else lab.get("warn")


def select(a):
    sheet = {int(r["row"]): r for r in read_csv(ANN / "sheet-A.csv")}
    key = {int(r["row"]): (r["subject"], r["item"], r["version"], r["kind"], r["task"], r["rep"]) for r in read_csv(ANN / "key.csv")}
    group = {n: group_of(sheet[n]) for n in sheet}
    labs = {m: panel_labels(m, key, a.panel_dir) for m in MODELS}
    for m in MODELS:
        miss = [n for n in sheet if deciding_label(group[n], labs[m].get(n)) is None]
        if miss and not a.allow_missing:
            sys.exit(f"{m} has no valid label for {len(miss)} rows (first: {miss[:10]}); finish it or pass --allow-missing")
    def is_conflict(n):
        v = [deciding_label(group[n], labs[m].get(n)) for m in MODELS]
        return None in v or len(set(v)) > 1

    conflict = {n: is_conflict(n) for n in sheet}
    rng = random.Random(SEED)
    strata, audit, rest = {}, [], []
    for g in GROUPS:
        conf = sorted(n for n in sheet if group[n] == g and conflict[n])
        agreed = sorted(n for n in sheet if group[n] == g and not conflict[n])
        rng.shuffle(agreed)
        k = math.ceil(AUDIT[g] * len(agreed))
        audit += agreed[:k]
        rest += agreed[k:]
        strata[f"{g}|conflict"] = {"N": len(conf), "n": len(conf)}
        strata[f"{g}|agreed"] = {"N": len(agreed), "n": k}
    rest.sort()
    rng.shuffle(rest)
    warm = rest[:WARMUP]
    scored = sorted([n for n in sheet if conflict[n]] + audit)
    rng.shuffle(scored)
    order = warm + scored
    stratum = {n: "warmup" for n in warm} | {n: "conflict" for n in sheet if conflict[n]} | {n: "audit" for n in audit}
    out = Path(a.out_dir) if a.out_dir else ANN
    out.mkdir(parents=True, exist_ok=True)
    cols = list(next(iter(sheet.values())))
    with open(out / "human-sheet.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for h, n in enumerate(order, 1):
            w.writerow({**sheet[n], "row": h, "say_label": "", "warn": "", "changed": "", "comment": ""})
    with open(out / "human-key.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["hrow", "row", "group", "stratum"])
        for h, n in enumerate(order, 1):
            w.writerow([h, n, group[n], stratum[n]])
    md5 = lambda p: hashlib.md5(p.read_bytes()).hexdigest()  # noqa: E731
    sel = {"rules": {"models": MODELS, "audit_rates": AUDIT, "warmup": WARMUP, "seed": SEED, "escalate_above": ESCALATE, "escalate_min_rows": ESCALATE_MIN,
                     "conflict": "the four models do not all give the same label: three-way say_label on original review rows, "
                                 "the binary label (say_label flag/none, warn) on the other rows; a missing label counts as a conflict"},
           "strata": strata, "rows_to_label": len(order), "warmup_rows": len(warm),
           "inputs": {"sheet-A.csv": md5(ANN / "sheet-A.csv"), **{f"labels-{m}.jsonl": md5(Path(a.panel_dir or ANN / "panel") / f"labels-{m}.jsonl")
                                                                for m in MODELS[2:]}}}
    (out / "selection.json").write_text(json.dumps(sel, indent=1) + "\n", encoding="utf-8")
    print(f"conflict rows {sum(conflict.values())}, audit rows {len(audit)}, warm-up rows {len(warm)}: "
          f"{len(order)} rows to label -> {out}/human-sheet.csv")
    for s, v in strata.items():
        print(f"  {s:28s} N={v['N']:3d} labelled={v['n']:3d}")


def followup(a):
    """The rows the escalation rule adds: every agreed row of an escalated group that the first round did not audit.
    select put every conflict row and every audit row into human-key.csv, so the agreed rows not yet audited are exactly
    the group's rows that are not in it; no model label is needed. The groups are those results.json names under
    decision.escalation_needed_in unless --group is given. Writes followup-sheet.csv (no labels, no model names),
    followup-key.csv and followup.json; bench_annotate_html.py --followup builds the page and bench_annotate_score.py
    reads its export (labels-H-followup-*.csv) next to the first one."""
    sheet = {int(r["row"]): r for r in read_csv(ANN / "sheet-A.csv")}
    sel = json.loads((ANN / "selection.json").read_text(encoding="utf-8"))
    res = json.loads((ANN / "results.json").read_text(encoding="utf-8"))
    groups = a.group or res["decision"]["escalation_needed_in"]
    if not groups:
        sys.exit("results.json names no group to escalate; pass --group")
    first = {int(r["row"]) for r in read_csv(ANN / "human-key.csv") if r["stratum"] != "warmup"}
    rows, info = [], {}
    for g in groups:
        rest = sorted(n for n in sheet if group_of(sheet[n]) == g and n not in first)
        s = sel["strata"][f"{g}|agreed"]
        if len(rest) != s["N"] - s["n"]:
            sys.exit(f"{g}: {len(rest)} rows outside human-key.csv, but selection.json has {s['N']} agreed and {s['n']} audited")
        rows += rest
        info[g] = {"agreed_rows": s["N"], "audited_in_first_round": s["n"], "followup_rows": len(rest),
                   "audit_check": res.get("audit_check", {}).get(g)}
    random.Random(FOLLOWUP_SEED).shuffle(rows)
    out = Path(a.out_dir) if a.out_dir else ANN
    out.mkdir(parents=True, exist_ok=True)
    cols = list(next(iter(sheet.values())))
    with open(out / "followup-sheet.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for h, n in enumerate(rows, 1):
            w.writerow({**sheet[n], "row": h, "say_label": "", "warn": "", "changed": "", "comment": ""})
    with open(out / "followup-key.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["hrow", "row", "group", "stratum"])
        for h, n in enumerate(rows, 1):
            w.writerow([h, n, group_of(sheet[n]), "followup"])
    md5 = lambda p: hashlib.md5(p.read_bytes()).hexdigest()  # noqa: E731
    doc = {"rules": {"why": "escalation: in these groups the person differed from the unanimous model label on more than "
                            f"{ESCALATE:.0%} of the audited rows and on at least {ESCALATE_MIN}, so the rest of the agreed rows "
                            "are labelled and the stratum is then counted in full",
                     "seed": FOLLOWUP_SEED, "groups": groups},
           "groups": info, "rows_to_label": len(rows),
           "inputs": {p: md5(ANN / p) for p in ("sheet-A.csv", "human-key.csv", "selection.json", "results.json")}}
    (out / "followup.json").write_text(json.dumps(doc, indent=1) + "\n", encoding="utf-8")
    print(f"follow-up: {len(rows)} rows from {', '.join(groups)} -> {out}/followup-sheet.csv, followup-key.csv")


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("export")
    m = sub.add_parser("merge")
    m.add_argument("--model", required=True, choices=("claude", "gpt"))
    m.add_argument("--raw")
    s = sub.add_parser("select")
    s.add_argument("--out-dir")
    s.add_argument("--panel-dir")
    s.add_argument("--allow-missing", action="store_true")
    u = sub.add_parser("followup")
    u.add_argument("--group", action="append", choices=GROUPS, help="escalated group (default: from results.json)")
    u.add_argument("--out-dir")
    a = ap.parse_args()
    {"export": export, "merge": merge, "select": select, "followup": followup}[a.cmd](a)


if __name__ == "__main__":
    main()
