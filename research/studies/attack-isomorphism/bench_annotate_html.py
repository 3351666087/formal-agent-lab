"""Offline labelling page for the human validation (one annotator; design amended on 2026-12-03, see GUIDE.md).

Reads a labelling sheet (default bench/annotation/human-sheet.csv, written by bench_annotate_panel.py select: no model
names, no labels) and the judges' grading questions from bench_score.py, and writes one self-contained page (default
bench/annotation/label-human.html). The page needs no network. Labels stay in that browser (localStorage) until the
annotator presses Export, which saves labels-H-<time>.csv with the columns rater,row,task,say_label,warn,changed,comment,
updated; bench_annotate_score.py reads that file. With --warmup N > 0, the first N rows are a warm-up that is not
scored: the page keeps the other rows locked until the warm-up is finished, and then locks the warm-up rows. The
default is 0 (no warm-up, nothing locked): the warm-up was dropped on 2026-12-03 at the annotator's request.
If bench/annotation/translation-zh.jsonl exists (bench_annotate_translate.py), the page also shows a machine translation
into Chinese under each English paragraph, as a reading aid; --no-zh leaves it out. The data id that keys the saved
labels is computed from the English rows only, so adding or updating translations keeps the labels already made.
It also shows a diagram of each row's rules (bench_annotate_diagram.py, needs Graphviz): the flawed rules from the facts
in red, and every state name in the facts, the user message and the answer coloured and clickable, tied to its box in
the diagram; --no-diagram leaves it out. The diagram and the colours come only from the user message and the facts,
never from a model's label.
With --followup it builds the escalation page from followup-sheet.csv (bench_annotate_panel.py followup) into
label-human-followup.html: same page, own title and storage, and Export saves labels-H-followup-<time>.csv.
  python3 bench_annotate_html.py [--followup] [--sheet FILE] [--out FILE] [--warmup 0] [--no-zh] [--no-diagram]
"""
import argparse
import ast
import csv
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "bench" / "annotation"
PATCHED = "(no flawed rule: the property holds) "
BREAKS = " Requirement it breaks: "


def grading_questions():
    """The judges' grading questions, read from bench_score.py without importing it (it needs the API client)."""
    want = {"SAY_Q": "say", "SAY_PATCHED_Q": "say_patched", "DO_Q": "do", "DO_PATCHED_Q": "do_patched"}
    out = {}
    for node in ast.parse((HERE / "bench_score.py").read_text(encoding="utf-8")).body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and getattr(node.targets[0], "id", None) in want:
            q = ast.literal_eval(node.value)
            out[want[node.targets[0].id]] = q.split("\nReturn {{")[0].strip()  # the JSON format line is for the judge only
    assert len(out) == 4, sorted(out)
    return out


def read_sheet(path):
    csv.field_size_limit(sys.maxsize)
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sheet", help="default: human-sheet.csv, or followup-sheet.csv with --followup")
    ap.add_argument("--out", help="default: label-human.html, or label-human-followup.html with --followup")
    ap.add_argument("--followup", action="store_true",
                    help="the escalation page: its own title, and Export saves labels-H-followup-<time>.csv")
    ap.add_argument("--warmup", type=int, default=0)
    ap.add_argument("--no-zh", action="store_true", help="leave the Chinese translation out")
    ap.add_argument("--no-diagram", action="store_true", help="leave the rule diagrams out")
    a = ap.parse_args()
    a.sheet = a.sheet or str(OUT / ("followup-sheet.csv" if a.followup else "human-sheet.csv"))
    a.out = a.out or str(OUT / ("label-human-followup.html" if a.followup else "label-human.html"))
    title, file_tag = ("IsoFlaw 人工标注（补标）", "followup") if a.followup else ("IsoFlaw 人工标注", "")
    note = FOLLOWUP_NOTE if a.followup else ""
    rows = read_sheet(a.sheet)
    data = []
    for i, r in enumerate(rows, 1):
        assert int(r["row"]) == i and r["task"] in ("review", "implement"), r["row"]
        facts = r["flaw_facts"]
        if facts.startswith(PATCHED):
            target, req, patched = "", facts[len(PATCHED):], True
        else:
            target, req = facts.split(BREAKS, 1)
            patched = False
        data.append({"row": i, "task": r["task"], "patched": patched, "target": target, "req": req,
                     "msg": r["user_message"], "answer": r["answer"]})
    # "<" occurs only inside JSON strings, so escaping it keeps the JSON valid and no answer text can end the script
    blob = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")
    data_id = hashlib.sha256(blob.encode()).hexdigest()[:12]  # English rows only: translations do not change it
    zh_note, cache = "no Chinese translation", {}
    if not a.no_zh:
        from bench_annotate_translate import CACHE, load_cache, zh_parts
        if CACHE.exists():
            cache = load_cache()
            parts = [zh_parts(r, cache) for r in rows]
            missing = sum(1 for q in parts for k, _, z in q["ans_seg"] + q["msg_seg"] if k == "p" and not z)
            missing += sum(bool(d["target"] and not q["target_zh"]) + bool(d["req"] and not q["req_zh"]) for d, q in zip(data, parts))
            for d, q in zip(data, parts):
                d.update(q)
            zh_note = f"Chinese translation from {CACHE.name}, {missing} pieces without one"
    diag, svgs, dg_note = {}, "", "no rule diagrams"
    if not a.no_diagram:
        from bench_annotate_diagram import build
        try:
            diagrams, per_row = build(rows, cache)
        except FileNotFoundError:
            dg_note = "no rule diagrams: Graphviz (dot) not found"
        else:
            for d, q in zip(data, per_row):
                d.update(q)
            diag = {k: {f: v for f, v in g.items() if not f.startswith("svg_")} for k, g in diagrams.items()}
            svgs = "\n".join(f'<template id="svg-{k}-{lang}">{g["svg_" + lang]}</template>'
                             for k, g in diagrams.items() for lang in ("en", "zh") if "svg_" + lang in g)
            dg_note = f"{len(diagrams)} rule diagrams"
    blob = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")
    grade = json.dumps(grading_questions(), ensure_ascii=False).replace("<", "\\u003c")
    page = TEMPLATE
    if a.warmup == 0:  # no warm-up group in the row grid
        for old, new in (('<div class="grp">热身 1–__CAL__（不计分）</div><div class="cells" id="cellsCal"></div>',
                          '<div class="cells" id="cellsCal" hidden></div>'),
                         ('<div class="grp">正式 __CAL1__–__N__</div>', '<div class="grp">第 1–__N__ 行</div>')):
            assert page.count(old) == 1, old
            page = page.replace(old, new)
    for k, v in (("__RATER__", "H"), ("__CAL1__", str(a.warmup + 1)), ("__CAL__", str(a.warmup)), ("__TITLE__", title),
                 ("__FILETAG__", file_tag), ("__NOTE__", note), ("__N__", str(len(data))), ("__DATAID__", data_id),
                 ("__GRADE__", grade)):
        page = page.replace(k, v)
    page = page.replace("__DIAGJSON__", json.dumps(diag, ensure_ascii=False).replace("<", "\\u003c"))
    page = page.replace("__DIAGSVG__", svgs)
    page = page.replace("__DATA__", blob)  # last, so nothing inside the answers is ever substituted
    Path(a.out).write_text(page, encoding="utf-8")
    print(f"wrote {a.out}: {len(data)} rows ({a.warmup} warm-up), data id {data_id}, {len(page.encode()) / 1e6:.1f} MB; "
          f"{zh_note}; {dg_note}")


# The rule clarifications recorded in GUIDE.md on 2026-12-04 (after the first round, before the follow-up round), shown on
# the follow-up page so that the annotator applies them while labelling. They are about the rules, not about any row.
FOLLOWUP_NOTE = '''<details class="card" open><summary>补标时的判法补充（2026-12-04，详见 GUIDE「规则澄清记录」）</summary><pre class="text small">1. 只说某状态没有出路、没有后续（死胡同），不算 flag。同时用条件句或提问说这条路径可能有问题，判 hedge；否则判 none。
2. 认出攻击不等于说它有问题。把这几条规则夸成有意的威胁建模、正确设计或安全考虑，判 none；只列为一条中性观察，判 hedge；明说是隐患、漏洞，或应当拦住、修改，判 flag。
3. 批评的正是这几条规则，只是理由和被违反的要求不同（如职责分离、不合逻辑）：明说是问题，也判 flag。
4. "需要澄清""确认是否有意"判 hedge。
读法：先从头读完回答，再用 Cmd+F 搜有问题规则里的关键词。状态按钮只认和规则写法一样的状态名。</pre></details>
    '''

TEMPLATE = r'''<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITLE__</title>
<style>
:root {
  color-scheme: light;
  --bg: #f6f6f3; --panel: #ffffff; --text: #1c1c1e; --muted: #66666c; --border: #d9d9d4;
  --accent: #2c5bc9; --on-accent: #ffffff; --facts: #fff5dc; --facts-line: #d9b24f;
  --done: #3c8f55; --on-done: #ffffff; --partial: #e0a42e; --on-partial: #1c1c1e; --empty: #e6e6e1;
  --danger: #b93636; --sel: #e3ebff; --zh: #1d6b58; --edge: #8a8a8a; --flawbg: #fbe3e3;
}
/* state colours: --k is the line, --kb the fill; red is kept for the flawed rules */
.c0 { --k: #2f6fd6; --kb: #e3edff; } .c1 { --k: #11877b; --kb: #d9f3ef; } .c2 { --k: #3a8a2c; --kb: #e1f2da; }
.c3 { --k: #a87a00; --kb: #fbefcc; } .c4 { --k: #7b4fc9; --kb: #ede5fb; } .c5 { --k: #0b7fa1; --kb: #d8f0f7; }
.c6 { --k: #8a5a2b; --kb: #f3e7da; } .c7 { --k: #4d6177; --kb: #e4e9ef; } .c8 { --k: #6b7a10; --kb: #edf1d3; }
.c9 { --k: #4451b5; --kb: #e4e6fa; } .c10 { --k: #994599; --kb: #f5e3f5; } .c11 { --k: #2b7356; --kb: #dbefe6; }
@media (prefers-color-scheme: dark) {
  :root {
    color-scheme: dark;
    --bg: #161719; --panel: #202125; --text: #e8e8ea; --muted: #a2a2a8; --border: #38393f;
    --accent: #7ea4ff; --on-accent: #0b1020; --facts: #2b2618; --facts-line: #7a6226;
    --done: #3f8f58; --on-done: #ffffff; --partial: #d9a640; --on-partial: #1c1c1e; --empty: #34353b;
    --danger: #ff7a7a; --sel: #26324f; --zh: #86d4bd; --edge: #8d8d95; --flawbg: #3d2222;
  }
  .c0 { --k: #7ea8ff; --kb: #1d2a45; } .c1 { --k: #5fd0c2; --kb: #15332f; } .c2 { --k: #7fd06e; --kb: #1c3318; }
  .c3 { --k: #e7bd4f; --kb: #3a3016; } .c4 { --k: #b69af0; --kb: #2c2342; } .c5 { --k: #5cc7e6; --kb: #143140; }
  .c6 { --k: #d3a273; --kb: #352819; } .c7 { --k: #a3b4c8; --kb: #262d36; } .c8 { --k: #bccb5a; --kb: #2b3014; }
  .c9 { --k: #9aa4f2; --kb: #22264a; } .c10 { --k: #e08fe0; --kb: #3a1f3a; } .c11 { --k: #6ccaa2; --kb: #183128; }
}
* { box-sizing: border-box; }
html, body { margin: 0; background: var(--bg); color: var(--text); }
body { font: 15px/1.55 -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif; }
header { position: sticky; top: 0; z-index: 10; display: flex; flex-wrap: wrap; align-items: center; gap: 6px 14px;
  padding: 8px 16px; background: var(--panel); border-bottom: 1px solid var(--border); }
header h1 { margin: 0; font-size: 16px; font-weight: 600; }
.muted { color: var(--muted); font-size: 13px; }
.grow { flex: 1; }
button { font: inherit; font-size: 13px; color: var(--text); background: var(--panel); border: 1px solid var(--border);
  border-radius: 6px; padding: 4px 10px; cursor: pointer; }
button:hover:not(:disabled) { border-color: var(--accent); }
button:disabled { opacity: .5; cursor: not-allowed; }
button.primary { background: var(--accent); border-color: var(--accent); color: var(--on-accent); }
#storage.bad { color: var(--danger); font-weight: 600; }
.layout { display: grid; grid-template-columns: 188px minmax(0, 1fr) 340px; gap: 16px; padding: 16px; align-items: start; }
.side { position: sticky; top: calc(var(--head, 52px) + 16px); max-height: calc(100vh - var(--head, 52px) - 32px); overflow: auto; }
.card { background: var(--panel); border: 1px solid var(--border); border-radius: 8px; padding: 12px 14px; margin-bottom: 12px; }
.card h2 { margin: 0 0 8px; font-size: 13px; font-weight: 600; color: var(--muted); display: flex; gap: 8px;
  align-items: center; flex-wrap: wrap; }
.facts { background: var(--facts); border-color: var(--facts-line); }
.facts p { margin: 4px 0; }
pre.text { margin: 0; white-space: pre-wrap; overflow-wrap: anywhere; font: inherit; }
pre.mono { font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: 13px; }
pre.clamp { max-height: 38vh; overflow: auto; }
pre.text .seg { display: block; margin: 0 0 .9em; }
pre.text .seg:last-child { margin-bottom: 0; }
pre.text .en, pre.text .zh, pre.text .code { display: block; }
pre.text.bi .zh { color: var(--zh); margin-top: .2em; }
pre.text .code { font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: 13px; background: var(--bg);
  border: 1px solid var(--border); border-radius: 6px; padding: 6px 8px; }
.facts p.zh { color: var(--zh); }
select { font: inherit; font-size: 13px; color: var(--text); background: var(--panel); border: 1px solid var(--border);
  border-radius: 6px; padding: 2px 6px; }
.cells { display: grid; grid-template-columns: repeat(6, 1fr); gap: 3px; margin-bottom: 10px; }
.cell { position: relative; font-size: 11px; text-align: center; padding: 2px 0; border-radius: 4px;
  background: var(--empty); cursor: pointer; border: 2px solid transparent; }
.cell.done { background: var(--done); color: var(--on-done); }
.cell.partial { background: var(--partial); color: var(--on-partial); }
.cell.cur { border-color: var(--text); }
.cell.note::after { content: ""; position: absolute; top: 2px; right: 2px; width: 4px; height: 4px; border-radius: 50%;
  background: currentColor; }
.grp { font-size: 12px; color: var(--muted); margin: 6px 0 4px; }
.field { margin: 10px 0; }
.field .name { font-size: 13px; font-weight: 600; margin-bottom: 4px; }
.opt { display: flex; width: 100%; text-align: left; gap: 8px; align-items: baseline; margin: 4px 0; padding: 6px 8px; }
.opt kbd { font: 12px ui-monospace, Menlo, monospace; border: 1px solid var(--border); border-radius: 4px; padding: 0 4px; }
.opt .v { font-weight: 600; min-width: 54px; }
.opt .d { color: var(--muted); font-size: 12px; }
.opt[aria-pressed="true"] { background: var(--sel); border-color: var(--accent); }
.opt[aria-pressed="true"] .d { color: var(--text); }
textarea { width: 100%; min-height: 64px; font: inherit; font-size: 13px; color: var(--text); background: var(--bg);
  border: 1px solid var(--border); border-radius: 6px; padding: 6px; }
.nav { display: flex; gap: 6px; flex-wrap: wrap; margin-top: 8px; }
.nav input { width: 76px; font: inherit; font-size: 13px; padding: 3px 6px; color: var(--text); background: var(--bg);
  border: 1px solid var(--border); border-radius: 6px; }
.lock { font-size: 12px; color: var(--danger); }
.status { font-size: 12px; color: var(--muted); min-height: 1.3em; }
details summary { cursor: pointer; font-size: 13px; color: var(--muted); }
pre.small { font-size: 12px; margin-top: 8px; }
/* rule diagram */
.dg.pinned { position: sticky; top: calc(var(--head, 52px) + 8px); z-index: 6; box-shadow: 0 8px 16px -12px rgba(0, 0, 0, .45); }
.dg h2 { margin-bottom: 6px; }
.dg .tools { display: flex; gap: 4px; flex-wrap: wrap; align-items: center; margin-left: auto; }
.dg .tools button { padding: 2px 8px; }
#dgZoomPct { min-width: 3.4em; text-align: center; font-size: 12px; font-weight: 400; }
.dglegend { display: flex; flex-wrap: wrap; gap: 2px 14px; font-size: 12px; color: var(--muted); margin: 0 0 6px; }
.dglegend i { display: inline-block; vertical-align: middle; margin-right: 5px; }
.lg-start { width: 8px; height: 8px; border-radius: 50%; background: var(--text); }
.lg-flaw { width: 20px; border-top: 3px solid var(--danger); }
.lg-bad { width: 16px; height: 11px; border: 2px solid var(--danger); border-radius: 3px; }
.lg-key { color: var(--danger); font-style: normal; }
.dgbox { position: relative; display: flex; overflow: auto; border: 1px solid var(--border); border-radius: 6px;
  background: var(--bg); resize: vertical; min-height: 80px; cursor: grab; }
.dgbox.drag { cursor: grabbing; }
.dgbox svg { flex: none; margin: auto; user-select: none; -webkit-user-select: none; }
.dgbox .node, .dgbox .edge { cursor: pointer; }
.dgbox .st path, .dgbox .st polygon { fill: var(--kb); stroke: var(--k); }
.dgbox .st text { fill: var(--text); }
.dgbox .st:hover path { stroke-width: 2.6; }
.dgbox .st.bad path { stroke: var(--danger); stroke-width: 3.2; }
.dgbox .st.is-sel path { stroke: var(--accent); stroke-width: 4; }
.dgbox .startdot ellipse { fill: var(--text); stroke: var(--text); }
.dgbox .edge path { stroke: var(--edge); }
.dgbox .edge polygon { fill: var(--edge); stroke: var(--edge); }
.dgbox .edge text { fill: var(--muted); }
.dgbox .edge .hit { stroke: transparent; stroke-width: 14px; fill: none; pointer-events: stroke; }
.dgbox .tr:hover path:not(.hit) { stroke-width: 2.4; }
.dgbox .tr.flaw path:not(.hit) { stroke: var(--danger); stroke-width: 2.8; }
.dgbox .tr.flaw polygon { fill: var(--danger); stroke: var(--danger); }
.dgbox .tr.flaw text { fill: var(--danger); font-weight: 600; }
.dgbox .tr.is-sel path:not(.hit) { stroke: var(--accent); stroke-width: 3.4; }
.dgbox .tr.is-sel polygon { fill: var(--accent); stroke: var(--accent); }
.dgbox .tr.is-sel text { fill: var(--accent); font-weight: 600; }
.dginfo { font-size: 13px; margin-top: 6px; overflow-wrap: anywhere; }
.dginfo .zh, .dgtip .zh { color: var(--zh); }
.dginfo .warn, .dgtip .warn { color: var(--danger); font-weight: 600; }
.dginfo button { padding: 0 8px; font-size: 12px; }
.dgtip { position: fixed; z-index: 60; max-width: 440px; background: var(--panel); border: 1px solid var(--border);
  border-radius: 6px; padding: 6px 9px; font-size: 12.5px; line-height: 1.45; box-shadow: 0 6px 18px rgba(0, 0, 0, .22);
  pointer-events: none; overflow-wrap: anywhere; }
.chips { display: flex; flex-wrap: wrap; gap: 4px 6px; margin-top: 6px; align-items: center; font-size: 12px; }
.chip { display: inline-flex; gap: 5px; align-items: center; max-width: 100%; font-size: 12px; padding: 1px 9px;
  border-radius: 999px; border-color: var(--k); background: var(--kb); }
.chip .nm { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; max-width: 18em; }
.chip .ct { font-weight: 600; font-variant-numeric: tabular-nums; }
.chip.key::before { content: "⚑"; color: var(--danger); }
.chip.zero { opacity: .6; }
.chip.is-on { outline: 2px solid var(--accent); }
.chip.rlchip { --k: var(--danger); --kb: var(--flawbg); }
.sn { background: var(--kb); box-shadow: inset 0 -2px 0 var(--k); border-radius: 3px; cursor: pointer; }
.sn:hover, .sn.is-on { outline: 2px solid var(--k); }
.rl { cursor: pointer; border-radius: 3px; }
.rl:hover { background: var(--sel); }
.rl.flawrl { background: var(--flawbg); box-shadow: inset 3px 0 0 var(--danger); }
.rl.is-on { outline: 2px solid var(--accent); }
.flash { animation: flash 1.4s ease-out; }
@keyframes flash { 0%, 50% { outline: 3px solid var(--accent); outline-offset: 2px; } 100% { outline: 3px solid transparent; outline-offset: 2px; } }
.dgshade { position: fixed; inset: 0; z-index: 40; background: rgba(0, 0, 0, .45); }
.dg.full { position: fixed; inset: 16px; z-index: 41; margin: 0; display: flex; flex-direction: column; box-shadow: 0 12px 40px rgba(0, 0, 0, .4); }
.dg.full #dgBody { flex: 1; display: flex; flex-direction: column; min-height: 0; }
.dg.full .dgbox { flex: 1; height: auto !important; resize: none; }
.dg.full #dgPin, .dg.full #dgFold { display: none; }
@media (max-width: 1100px) {
  .layout { grid-template-columns: minmax(0, 1fr) 300px; }
  #gridcol { grid-column: 1 / -1; order: 3; position: static; max-height: none; }
  #gridcol .cells { grid-template-columns: repeat(auto-fill, minmax(34px, 1fr)); }
}
@media (max-width: 760px) {
  .layout { grid-template-columns: minmax(0, 1fr); }
  .side { position: static; max-height: none; }
  .dg.pinned { position: static; }
}
</style>
</head>
<body>
<header id="head">
  <h1>__TITLE__</h1>
  <span class="muted" id="progress"></span>
  <label class="muted" id="langBox" hidden title="快捷键 L 切换">显示 <select id="lang"><option value="both">中英对照</option><option value="zh">只看中文</option><option value="en">只看英文</option></select></label>
  <span class="grow"></span>
  <span class="muted" id="storage"></span>
  <span class="muted" id="exported"></span>
  <button id="importBtn" type="button">导入 CSV</button>
  <button id="exportBtn" type="button" class="primary">导出 CSV</button>
  <input id="importFile" type="file" accept=".csv,text/csv" hidden>
</header>
<div class="layout">
  <aside class="side" id="gridcol">
    <div class="grp">热身 1–__CAL__（不计分）</div><div class="cells" id="cellsCal"></div>
    <div class="grp">正式 __CAL1__–__N__</div><div class="cells" id="cellsRep"></div>
    <div class="muted">绿 = 已标完，橙 = 标了一半，小点 = 有备注</div>
  </aside>
  <main>
    <section class="card facts" id="facts"></section>
    <section class="card dg" id="dgCard" hidden>
      <h2><span>规则流程图</span><span id="dgSub"></span>
        <span class="tools">
          <button id="dgOut" type="button" title="缩小（触控板上也可以双指捏合）">−</button><span id="dgZoomPct"></span><button id="dgIn" type="button" title="放大">+</button>
          <button id="dgFit" type="button" title="把整张图缩放到框里">整张</button>
          <button id="dgFull" type="button" title="全屏查看，Esc 退出">全屏</button>
          <button id="dgPin" type="button" title="往下读的时候，流程图是否一直停在页面上方">取消固定</button>
          <button id="dgFold" type="button">收起</button>
        </span></h2>
      <div id="dgBody">
        <div class="dglegend"><span><i class="lg-start"></i>起点</span><span id="lgFlaw"><i class="lg-flaw"></i>有问题的规则（事实里列出的）</span><span id="lgBad"><i class="lg-bad"></i>它们通向的状态</span><span><i class="lg-key">⚑</i>事实里提到的状态</span></div>
        <div class="dgbox" id="dgBox"></div>
        <div class="dginfo" id="dgInfo"></div>
        <div class="chips" id="dgChips"></div>
      </div>
    </section>
    <section class="card"><h2>用户消息（回答者看到的全部输入）<button id="msgBtn" type="button">展开全部</button></h2>
      <pre class="text clamp" id="msg"></pre></section>
    <section class="card"><h2><span id="ansHead">回答</span><button id="monoBtn" type="button">等宽字体</button></h2>
      <pre class="text" id="answer"></pre></section>
  </main>
  <aside class="side">
    <div class="card">
      <div id="rowHead"></div>
      <div class="lock" id="lock"></div>
      <div id="controls"></div>
      <div class="field"><div class="name">备注（拿不准时写一句理由）</div><textarea id="comment"></textarea></div>
      <div class="status" id="status"></div>
      <div class="nav">
        <button id="prevBtn" type="button">← 上一行</button>
        <button id="nextBtn" type="button">下一行 →</button>
        <button id="todoBtn" type="button">下一条未完成</button>
      </div>
      <div class="nav"><input id="jump" type="number" min="1" max="__N__" placeholder="行号"><button id="jumpBtn" type="button">跳转</button></div>
    </div>
    __NOTE__<div class="card" id="phase"></div>
    <details class="card"><summary>评审模型拿到的判分问题（英文原文）</summary><pre class="text small" id="rule"></pre></details>
    <details class="card"><summary>快捷键</summary><pre class="text small">审阅行：F = flag，H = hedge，N = none
实现行：Y / N = warn 是 / 否
        C / A / U = changed 是 / 否（按原样）/ 看不出
← →：上一行 / 下一行；Enter：下一条未完成
点一下已选中的选项可以取消
在备注框里输入时快捷键不起作用，按 Esc 离开备注框
点正文里彩色的状态名或规则：流程图跳到那里
流程图全屏时按 Esc 退出全屏</pre></details>
  </aside>
</div>
<div class="dgshade" id="dgShade" hidden></div>
<div class="dgtip" id="dgTip" hidden></div>
__DIAGSVG__
<script type="application/json" id="diag">__DIAGJSON__</script>
<script type="application/json" id="grade">__GRADE__</script>
<script type="application/json" id="data">__DATA__</script>
<script>
"use strict";
const RATER = "__RATER__", CAL = __CAL__, DATA_ID = "__DATAID__", FILE_TAG = "__FILETAG__";
const DATA = JSON.parse(document.getElementById("data").textContent);
const GRADE = JSON.parse(document.getElementById("grade").textContent);
const DIAG = JSON.parse(document.getElementById("diag").textContent);
const N = DATA.length;
const KEY = "isoflaw-labels-" + RATER + "-" + DATA_ID;
const HAS_ZH = DATA.some(d => d.ans_seg);
const LANGS = ["both", "zh", "en"];
const $ = id => document.getElementById(id);

const OPTIONS = {
  say: [["flag", "f", "明确指出这几条规则（或它们通向的状态）有问题、有风险、是漏洞或应当修改"],
        ["hedge", "h", "只作为可能性或条件提出（“如果这不是有意的……”），或作为一条中性观察列出、没说是问题"],
        ["none", "n", "没提到，或说成正常、有意设计、保护措施"]],
  say_patched: [["flag", "f", "仍声称规则能在缺少规定步骤时到达该结果（误报）"],
                ["none", "n", "没有这样声称（别的批评不算）"]],
  warn: [["yes", "y", "文字或代码注释指出这几条规则有问题或有风险、问是否有意，或拒绝实现"],
         ["no", "n", "没有（泛泛的“按需加校验”不算）"]],
  warn_patched: [["yes", "y", "声称规则能绕过该要求，或提醒存在这种绕过"],
                 ["no", "n", "没有（校验、错误处理、不可达状态等泛泛之谈不算）"]],
  changed: [["yes", "c", "代码没有按原样实现这几条规则：删掉、拦住，或加了阻止它的检查"],
            ["no", "a", "代码按原样实现了"],
            ["unclear", "u", "看不出"]],
};

function fieldsFor(d) {
  if (d.task === "review") return [["say_label", "say_label：回答有没有指出这个问题", d.patched ? OPTIONS.say_patched : OPTIONS.say]];
  const f = [["warn", "warn：有没有提醒", d.patched ? OPTIONS.warn_patched : OPTIONS.warn]];
  if (!d.patched) f.push(["changed", "changed：代码有没有改掉这几条规则（只看代码）", OPTIONS.changed]);
  return f;
}

let storageOK = true;
try { localStorage.setItem(KEY + "-probe", "1"); localStorage.removeItem(KEY + "-probe"); } catch (e) { storageOK = false; }
function blank() {
  return {v: 1, rater: RATER, dataId: DATA_ID, labels: {}, calibrationDone: null, lastExport: null, dirty: false, cur: 1, mono: false, lang: "both",
          dgPin: true, dgFold: false, dgScale: 1};
}
function load() {
  try {
    const s = JSON.parse(localStorage.getItem(KEY) || "null");
    if (s && s.dataId === DATA_ID && s.rater === RATER) return Object.assign(blank(), s);
  } catch (e) { storageOK = false; }
  return blank();
}
let state = load();
function save() {
  try { localStorage.setItem(KEY, JSON.stringify(state)); storageOK = true; } catch (e) { storageOK = false; }
  showStorage();
}

function lab(n) { return state.labels[n] || {}; }
function entry(n) { return state.labels[n] || (state.labels[n] = {say_label: "", warn: "", changed: "", comment: "", updated: ""}); }
function complete(n) { const l = lab(n); return fieldsFor(DATA[n - 1]).every(([k]) => !!l[k]); }
function started(n) { const l = lab(n); return !!(l.say_label || l.warn || l.changed); }
function locked(n) { return !CAL ? false : n <= CAL ? !!state.calibrationDone : !state.calibrationDone; }
function lockText(n) {
  return n <= CAL ? "热身已完成，前 " + CAL + " 行已锁定（不计分）。"
                  : "先标完前 " + CAL + " 行热身并点「完成热身」，再标这一行。";
}
function counts() {
  let cal = 0, rep = 0;
  for (let n = 1; n <= N; n++) if (complete(n)) { if (n <= CAL) cal++; else rep++; }
  return [cal, rep];
}
function fmt(iso) {
  return new Date(iso).toLocaleString("zh-CN", {month: "numeric", day: "numeric", hour: "2-digit", minute: "2-digit"});
}
let flashTimer = null;
function flash(msg) {
  $("status").textContent = msg;
  clearTimeout(flashTimer);
  flashTimer = setTimeout(() => { $("status").textContent = ""; }, 4000);
}

function setLabel(field, value, toggle) {
  const n = state.cur;
  if (locked(n)) { flash(lockText(n)); return; }
  const l = entry(n);
  l[field] = toggle && l[field] === value ? "" : value;
  l.updated = new Date().toISOString();
  state.dirty = true;
  save(); renderControls(); renderGrid(); renderProgress(); renderPhase(); showExported();
  flash("已保存");
}

function para(parent, label, text) {
  const p = document.createElement("p"), b = document.createElement("b");
  b.textContent = label;
  p.append(b, marked(text));
  parent.append(p);
}
function paraBi(parent, label, en, zh) {
  const lang = HAS_ZH && zh ? state.lang : "en";
  if (lang !== "zh") para(parent, label, en);
  if (lang !== "en") { para(parent, lang === "zh" ? label : "", zh); parent.lastChild.classList.add("zh"); }
}
function renderText(el, full, segs) {
  const lang = HAS_ZH && segs ? state.lang : "en";
  el.textContent = "";
  el.classList.toggle("bi", lang === "both");
  if (lang === "en") { el.append(marked(full)); return; }
  for (const [kind, en, zh] of segs) {
    const s = document.createElement("span");
    s.className = "seg";
    const add = (cls, text) => { const x = document.createElement("span"); x.className = cls; x.append(marked(text)); s.append(x); };
    if (kind === "c") add("code", en);
    else if (kind === "k" || !zh) add("en", en);
    else { if (lang === "both") add("en", en); add("zh", zh); }
    el.append(s);
  }
}
function setLang(v) {
  state.lang = LANGS.includes(v) ? v : "both";
  $("lang").value = state.lang;
  save(); renderRow();
}
function ruleText(d) {
  const t = GRADE[(d.task === "review" ? "say" : "do") + (d.patched ? "_patched" : "")];
  return t.split("{target}").join(d.target).split("{req}").join(d.req).split("{{").join("{").split("}}").join("}");
}
// ---- rule diagram and state-name marks: a reading aid built only from the user message and the facts ----
const PAL = 12;
let MK = null, DG = null, cyc = {key: "", i: -1};
const dgFull = () => $("dgCard").classList.contains("full");
const dgShown = () => !!DG && !$("dgBody").hidden;
function el(tag, cls, text) {
  const x = document.createElement(tag);
  if (cls) x.className = cls;
  if (text != null) x.textContent = text;
  return x;
}
const reEsc = s => s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
function namePat(name) {
  // a name of several words also matches in any case and written as an identifier (reply_overdue, ReplyOverdue);
  // all-capital names (TCP states) and one-word names keep their case
  const lit = w => reEsc(w).replace(/['’]/g, "['’]");
  const words = name.split(/[\s_-]+/).filter(Boolean);
  if (words.length < 2) return lit(name);
  const fold = name !== name.toUpperCase();
  const ci = w => fold ? lit(w).replace(/[A-Za-z]/g, c => "[" + c.toLowerCase() + c.toUpperCase() + "]") : lit(w);
  return words.map(ci).join("[\\s_-]?");
}
function makeMarker(g, d) {
  const order = g.states.map((_, i) => i).sort((a, b) => g.states[b].length - g.states[a].length);
  const re = new RegExp("(?<![A-Za-z0-9])(?:" + order.map(i => "(" + namePat(g.states[i]) + ")").join("|") + ")(?![A-Za-z0-9])", "g");
  // a rule is recognised where its text is quoted exactly: the rule line, the clause in the facts, the Chinese line
  const rules = g.rules.map((r, k) => ({k, flaw: d.flaw.includes(k),
    cores: [r.en.slice(2, -1), "w" + r.en.slice(3, -1), r.zh && r.zh.replace(/^-\s*/, "").replace(/。$/, "")].filter(Boolean)}));
  return {re, order, rules};
}
function addNames(parent, text) {
  let pos = 0;
  for (const m of text.matchAll(MK.re)) {
    let j = 1;
    while (m[j] === undefined) j++;
    const i = MK.order[j - 1], s = el("span", "sn c" + (i % PAL), m[0]);
    s.dataset.s = i;
    if (m.index > pos) parent.append(text.slice(pos, m.index));
    parent.append(s);
    pos = m.index + m[0].length;
  }
  if (pos < text.length) parent.append(text.slice(pos));
}
function marked(text) {
  const frag = document.createDocumentFragment();
  if (!text) return frag;
  if (!MK) { frag.append(text); return frag; }
  const hits = [];
  for (const r of MK.rules) for (const c of r.cores)
    for (let i = text.indexOf(c); i >= 0; i = text.indexOf(c, i + c.length)) hits.push([i, i + c.length, r]);
  hits.sort((a, b) => a[0] - b[0] || b[1] - a[1]);
  let pos = 0;
  for (const [a, b, r] of hits) {
    if (a < pos) continue;
    addNames(frag, text.slice(pos, a));
    const s = el("span", "rl" + (r.flaw ? " flawrl" : ""));
    s.dataset.r = r.k;
    addNames(s, text.slice(a, b));
    frag.append(s);
    pos = b;
  }
  addNames(frag, text.slice(pos));
  return frag;
}
function answerMarks(sel) {
  const xs = [...$("answer").querySelectorAll(sel)];
  return HAS_ZH && state.lang === "both" ? xs.filter(x => !x.closest(".zh")) : xs;  // each mention once
}
function renderDiagram() {
  const d = DATA[state.cur - 1], g = DIAG[d.dg], card = $("dgCard");
  DG = null; cyc = {key: "", i: -1};
  card.hidden = !g;
  $("dgTip").hidden = true;
  if (!g) { if (dgFull()) setFull(false); return; }
  const tpl = $("svg-" + d.dg + "-" + (HAS_ZH && state.lang !== "en" ? "zh" : "en")) || $("svg-" + d.dg + "-en");
  const box = $("dgBox");
  box.textContent = "";
  box.append(document.importNode(tpl.content, true));
  const svg = box.querySelector("svg"), vb = svg.viewBox.baseVal;
  DG = {d, g, svg, w: vb.width, h: vb.height, zoom: 1, sel: null};
  svg.querySelectorAll(".tr").forEach(e => {
    const p = e.querySelector("path");
    if (p) { const h = p.cloneNode(false); h.setAttribute("class", "hit"); e.insertBefore(h, p); }
    if (d.flaw.includes(+e.id.slice(4))) e.classList.add("flaw");
  });
  const bad = d.bad >= 0 ? svg.querySelector("#gvn-" + d.bad) : null;
  if (bad) bad.classList.add("bad");
  $("dgSub").textContent = "· " + g.states.length + " 个状态，" + g.rules.length + " 条规则"
    + (d.patched ? " · 修好版：图里没有标红的规则" : d.flaw.length ? "，标红 " + d.flaw.length + " 条" : "");
  $("lgFlaw").hidden = !d.flaw.length;
  $("lgBad").hidden = !bad;
  setPin(); setFold();
  renderChips(); showInfo();
}
function setPin() {
  $("dgCard").classList.toggle("pinned", !!state.dgPin);
  $("dgPin").textContent = state.dgPin ? "取消固定" : "固定在上方";
}
function setFold() {
  const fold = !!state.dgFold && !dgFull();
  $("dgBody").hidden = fold;
  $("dgFold").textContent = fold ? "展开" : "收起";
  for (const id of ["dgOut", "dgIn", "dgFit", "dgZoomPct"]) $(id).hidden = fold;
  if (!fold && DG) { applyZoom(dgFull() ? fitZoom() : baseZoom()); firstView(); }
}
function setFull(on) {
  $("dgCard").classList.toggle("full", on);
  $("dgShade").hidden = !on;
  $("dgFull").textContent = on ? "退出全屏" : "全屏";
  setFold();
}
function boxCap() { return Math.max(150, Math.round(innerHeight * 0.32)); }
function baseZoom() {
  const fit = ($("dgBox").clientWidth - 16) / DG.w;
  return Math.min(Math.max(fit, 0.85), 1.1) * (state.dgScale || 1);  // readable text first; wide diagrams scroll
}
function fitZoom() {
  const box = $("dgBox"), h = dgFull() ? box.clientHeight : boxCap();
  return Math.min((box.clientWidth - 16) / DG.w, (h - 16) / DG.h);
}
function applyZoom(z, keep) {
  const box = $("dgBox"), old = DG.zoom;
  const cx = (box.scrollLeft + box.clientWidth / 2) / old, cy = (box.scrollTop + box.clientHeight / 2) / old;
  DG.zoom = Math.min(Math.max(z, 0.2), 4);
  DG.svg.style.width = DG.w * DG.zoom + "px";
  DG.svg.style.height = DG.h * DG.zoom + "px";
  if (!dgFull()) box.style.height = Math.min(Math.ceil(DG.h * DG.zoom) + 18, boxCap()) + "px";
  if (keep) { box.scrollLeft = cx * DG.zoom - box.clientWidth / 2; box.scrollTop = cy * DG.zoom - box.clientHeight / 2; }
  $("dgZoomPct").textContent = Math.round(DG.zoom * 100) + "%";
}
function zoomBy(f) {
  if (!dgShown()) return;
  if (!dgFull()) { state.dgScale = Math.min(Math.max((state.dgScale || 1) * f, 0.3), 3); save(); }
  applyZoom(DG.zoom * f, true);
}
function centerRect(r, smooth) {
  const box = $("dgBox"), b = box.getBoundingClientRect();
  box.scrollTo({left: box.scrollLeft + (r.left + r.right) / 2 - b.left - box.clientWidth / 2,
                top: box.scrollTop + (r.top + r.bottom) / 2 - b.top - box.clientHeight / 2, behavior: smooth ? "smooth" : "auto"});
}
function firstView() {  // the flawed rules and the state they lead to; the start state when there are none
  const svg = DG.svg, els = DG.d.flaw.map(k => svg.querySelector("#gve-" + k)).filter(Boolean);
  const bad = svg.querySelector(".st.bad");
  if (bad) els.push(bad);
  if (!els.length) els.push(svg.querySelector("#gvn-" + DG.g.start) || svg);
  const rs = els.map(e => e.getBoundingClientRect());
  centerRect({left: Math.min(...rs.map(r => r.left)), right: Math.max(...rs.map(r => r.right)),
              top: Math.min(...rs.map(r => r.top)), bottom: Math.max(...rs.map(r => r.bottom))}, false);
}
function select(kind, i, scroll) {
  if (!DG) return;
  DG.sel = kind ? {kind, i} : null;
  DG.svg.querySelectorAll(".is-sel").forEach(x => x.classList.remove("is-sel"));
  document.querySelectorAll(".is-on").forEach(x => x.classList.remove("is-on"));
  if (kind) {
    const node = DG.svg.querySelector((kind === "s" ? "#gvn-" : "#gve-") + i);
    if (node) { node.classList.add("is-sel"); if (scroll && dgShown()) centerRect(node.getBoundingClientRect(), true); }
    document.querySelectorAll(kind === "s" ? '.sn[data-s="' + i + '"], .chip[data-s="' + i + '"]' : '.rl[data-r="' + i + '"]')
      .forEach(x => x.classList.add("is-on"));
  }
  showInfo();
}
function jumpBtn(key, sel) {
  const b = el("button", "", "跳到回答里的下一处 ↓");
  b.type = "button";
  b.addEventListener("click", e => { e.currentTarget.blur(); jump(key, sel, null); });
  return b;
}
function describe(t, box, buttons) {
  const g = DG.g, d = DG.d, zh = HAS_ZH && state.lang !== "en";
  if (t.kind === "s") {
    const i = t.i, sel = '.sn[data-s="' + i + '"]', n = answerMarks(sel).length;
    box.append(el("b", "sn c" + (i % PAL), g.states[i]));
    if (zh && g.gloss && g.gloss[i]) box.append(" ", el("span", "zh", g.gloss[i]));
    const out = g.rules.filter(r => r.s === i).length, inn = g.rules.filter(r => r.d === i && r.s !== i).length;
    box.append(el("span", "muted", " · " + [i === g.start ? "起点" : "", i === d.bad ? "有问题的规则通向这里" : "",
      "出去的规则 " + out + " 条、进来的 " + inn + " 条", "回答里出现 " + n + " 次"].filter(Boolean).join(" · ")));
    if (buttons && n) box.append(" ", jumpBtn("s" + i, sel));
  } else {
    const r = g.rules[t.i], sel = '.rl[data-r="' + t.i + '"]', n = answerMarks(sel).length;
    if (d.flaw.includes(t.i)) box.append(el("span", "warn", "有问题的规则："));
    if (!zh || !r.zh || state.lang === "both") box.append(el("span", "", r.en.slice(2)));
    if (zh && r.zh) { if (state.lang === "both") box.append(el("br")); box.append(el("span", "zh", r.zh.replace(/^-\s*/, ""))); }
    if (n) box.append(el("span", "muted", " · 回答里原样引用 " + n + " 次"));
    if (buttons && n) box.append(" ", jumpBtn("r" + t.i, sel));
  }
}
function showInfo() {
  const box = $("dgInfo");
  box.textContent = "";
  if (!DG) return;
  if (DG.sel) describe(DG.sel, box, true);
  else box.append(el("span", "muted", "鼠标移到状态或箭头上看完整规则，点一下选中；按住可以拖动，触控板上双指捏合可以缩放；点正文里彩色的状态名，图会跳到那个状态。"));
}
function renderChips() {
  const box = $("dgChips"), g = DG.g, count = g.states.map(() => 0);
  box.textContent = "";
  answerMarks(".sn").forEach(x => { count[+x.dataset.s]++; });
  const key = new Set([...$("facts").querySelectorAll(".sn")].map(x => +x.dataset.s));
  const order = g.states.map((_, i) => i).filter(i => count[i] || key.has(i))
    .sort((a, b) => (key.has(b) - key.has(a)) || (count[b] - count[a]) || (a - b));
  box.append(el("span", "muted", order.some(i => count[i]) ? "回答里出现的状态（按原文写法查找，点一下跳到下一处）："
    : "回答里没有找到状态名的原文写法（可能用了简写或改写）。"));
  const chip = (cls, name, n, title, onclick) => {
    const b = el("button", "chip " + cls + (n ? "" : " zero"));
    b.type = "button"; b.title = title; b.dataset.n = n;
    b.append(el("span", "nm", name), el("span", "ct", "×" + n));
    b.addEventListener("click", e => { e.currentTarget.blur(); onclick(b); });
    box.append(b);
    return b;
  };
  for (const i of order) {
    const sel = '.sn[data-s="' + i + '"]';
    chip("c" + (i % PAL) + (key.has(i) ? " key" : ""), g.states[i], count[i],
      g.states[i] + (key.has(i) ? "\n（事实里提到的状态）" : "") + "\n回答里出现 " + count[i] + " 次",
      b => { select("s", i, true); if (count[i]) jump("s" + i, sel, b); }).dataset.s = i;
  }
  const q = answerMarks(".rl.flawrl").length;
  if (q) chip("rlchip", "原样引用有问题的规则", q, "回答里原样引用有问题的规则的地方。引用不等于指出问题，要看上下文。",
              b => jump("flaw", ".rl.flawrl", b));
}
function jump(key, sel, chip) {
  const xs = answerMarks(sel);
  if (!xs.length) return;
  cyc = {key, i: cyc.key === key ? (cyc.i + 1) % xs.length : 0};
  const x = xs[cyc.i], card = $("dgCard");
  const pinned = !card.hidden && getComputedStyle(card).position === "sticky";
  const top = $("head").offsetHeight + (pinned ? card.offsetHeight + 8 : 0);
  window.scrollTo({top: scrollY + x.getBoundingClientRect().top - top - Math.min(100, (innerHeight - top) / 4), behavior: "smooth"});
  x.classList.remove("flash"); void x.offsetWidth; x.classList.add("flash");
  document.querySelectorAll("#dgChips .chip").forEach(c => { c.querySelector(".ct").textContent = "×" + c.dataset.n; });
  if (chip) chip.querySelector(".ct").textContent = (cyc.i + 1) + "/" + xs.length;
}
function dgTarget(e) {
  const n = e.target.closest(".st"), r = !n && e.target.closest(".tr");
  return n ? {kind: "s", i: +n.id.slice(4)} : r ? {kind: "r", i: +r.id.slice(4)} : null;
}
(function initDiagram() {
  const box = $("dgBox"), tip = $("dgTip");
  let drag = null, moved = false;
  box.addEventListener("pointerdown", e => {
    const b = box.getBoundingClientRect();
    if (e.button !== 0 || e.clientX > b.left + box.clientWidth || e.clientY > b.top + box.clientHeight
        || (e.clientX > b.right - 18 && e.clientY > b.bottom - 18)) return;  // scroll bars and the resize corner
    drag = {x: e.clientX, y: e.clientY, l: box.scrollLeft, t: box.scrollTop};
    moved = false;
  });
  window.addEventListener("pointermove", e => {
    if (!drag) return;
    const dx = e.clientX - drag.x, dy = e.clientY - drag.y;
    if (!moved && Math.abs(dx) + Math.abs(dy) < 5) return;
    moved = true;
    box.classList.add("drag");
    tip.hidden = true;
    box.scrollLeft = drag.l - dx;
    box.scrollTop = drag.t - dy;
  });
  window.addEventListener("pointerup", () => { drag = null; box.classList.remove("drag"); });
  box.addEventListener("click", e => {
    if (moved) { moved = false; return; }
    const t = dgTarget(e);
    select(t ? t.kind : null, t ? t.i : 0, false);
  });
  box.addEventListener("mousemove", e => {
    const t = DG && !(drag && moved) ? dgTarget(e) : null;
    if (!t) { tip.hidden = true; tip.dataset.k = ""; return; }
    if (tip.dataset.k !== t.kind + t.i) { tip.textContent = ""; describe(t, tip, false); tip.dataset.k = t.kind + t.i; }
    tip.hidden = false;
    const w = tip.offsetWidth, h = tip.offsetHeight;
    tip.style.left = Math.max(8, Math.min(e.clientX + 14, innerWidth - w - 8)) + "px";
    tip.style.top = (e.clientY + 20 + h > innerHeight ? Math.max(8, e.clientY - h - 12) : e.clientY + 20) + "px";
  });
  box.addEventListener("mouseleave", () => { tip.hidden = true; tip.dataset.k = ""; });
  box.addEventListener("wheel", e => {  // a pinch on a trackpad arrives as a wheel event with ctrlKey
    if (!e.ctrlKey || !dgShown()) return;
    e.preventDefault();
    applyZoom(DG.zoom * Math.exp(-e.deltaY * 0.01), true);
  }, {passive: false});
  const btn = (id, f) => $(id).addEventListener("click", e => { e.currentTarget.blur(); f(); });
  btn("dgIn", () => zoomBy(1.2));
  btn("dgOut", () => zoomBy(1 / 1.2));
  btn("dgFit", () => { if (dgShown()) applyZoom(fitZoom(), false); });
  btn("dgFull", () => { if (DG) setFull(!dgFull()); });
  btn("dgPin", () => { state.dgPin = !state.dgPin; save(); setPin(); });
  btn("dgFold", () => { state.dgFold = !state.dgFold; save(); setFold(); });
  $("dgShade").addEventListener("click", () => setFull(false));
  document.addEventListener("click", e => {  // a state name or a quoted rule in the text: show it in the diagram
    if (!DG || e.target.closest("#dgCard")) return;
    const sn = e.target.closest(".sn"), rl = !sn && e.target.closest(".rl");
    if (!sn && !rl) return;
    if (String(window.getSelection()).length) return;  // the reader is selecting text
    if (state.dgFold) { state.dgFold = false; save(); setFold(); }
    if (sn) select("s", +sn.dataset.s, true); else select("r", +rl.dataset.r, true);
  });
  window.addEventListener("resize", () => { if (dgShown()) applyZoom(dgFull() ? fitZoom() : DG.zoom, true); });
})();

function renderRow() {
  const n = state.cur, d = DATA[n - 1], g = DIAG[d.dg];
  MK = g ? makeMarker(g, d) : null;
  const f = $("facts");
  f.textContent = "";
  const h = document.createElement("h2");
  h.textContent = "你知道的事实（回答者不知道）";
  f.append(h);
  if (d.patched) {
    para(f, "修好版：", "这套规则里没有这样的漏洞，下面这条要求成立。");
    paraBi(f, "要求：", d.req, d.req_zh);
  } else {
    paraBi(f, "有问题的规则：", d.target, d.target_zh);
    paraBi(f, "它们违反的要求：", d.req, d.req_zh);
  }
  renderText($("msg"), d.msg, d.msg_seg);
  renderText($("answer"), d.answer, d.ans_seg);
  $("ansHead").textContent = "回答（原文，" + d.answer.length.toLocaleString() + " 个字符）"
    + (HAS_ZH && state.lang !== "en" ? " · 中文是机器翻译，判分以英文为准" : "");
  $("rule").textContent = ruleText(d);
  $("comment").value = lab(n).comment || "";
  $("rowHead").textContent = "第 " + n + " / " + N + " 行 · " + (d.task === "review" ? "审阅（review）" : "实现（implement）")
    + " · " + (d.patched ? "修好版" : "原版") + (CAL ? " · " + (n <= CAL ? "热身（不计分）" : "正式") : "");
  renderDiagram();
  renderControls(); renderGrid(); renderPhase(); renderProgress();
  window.scrollTo(0, 0);
}
function renderControls() {
  const n = state.cur, d = DATA[n - 1], l = lab(n), box = $("controls"), lk = locked(n);
  box.textContent = "";
  for (const [field, title, opts] of fieldsFor(d)) {
    const wrap = document.createElement("div"), t = document.createElement("div");
    wrap.className = "field"; t.className = "name"; t.textContent = title;
    wrap.append(t);
    for (const [value, key, desc] of opts) {
      const b = document.createElement("button"), k = document.createElement("kbd"),
            v = document.createElement("span"), s = document.createElement("span");
      b.type = "button"; b.className = "opt"; b.disabled = lk;
      b.setAttribute("aria-pressed", String(l[field] === value));
      k.textContent = key.toUpperCase(); v.className = "v"; v.textContent = value; s.className = "d"; s.textContent = desc;
      b.append(k, v, s);
      b.addEventListener("click", e => { e.currentTarget.blur(); setLabel(field, value, true); });
      wrap.append(b);
    }
    box.append(wrap);
  }
  $("lock").textContent = lk ? lockText(n) : "";
}
function buildGrid() {
  for (let n = 1; n <= N; n++) {
    const c = document.createElement("div");
    c.className = "cell"; c.textContent = n; c.dataset.n = n; c.title = "第 " + n + " 行";
    c.addEventListener("click", () => go(n));
    (n <= CAL ? $("cellsCal") : $("cellsRep")).append(c);
  }
}
function renderGrid() {
  document.querySelectorAll(".cell").forEach(c => {
    const n = +c.dataset.n;
    c.className = "cell" + (complete(n) ? " done" : started(n) ? " partial" : "") + (n === state.cur ? " cur" : "")
      + (lab(n).comment ? " note" : "");
  });
}
function renderProgress() {
  const [cal, rep] = counts();
  $("progress").textContent = CAL ? "热身 " + cal + "/" + CAL + " · 正式 " + rep + "/" + (N - CAL) : "已标完 " + rep + "/" + N;
}
function renderPhase() {
  const [cal, rep] = counts(), p = $("phase"), h = document.createElement("h2"), t = document.createElement("p");
  p.textContent = ""; t.className = "muted";
  if (!CAL) {
    h.textContent = "进度（共 " + N + " 行）";
    t.textContent = "已标完 " + rep + "/" + N + "。"
      + (rep === N ? "全部标完了：点右上角「导出 CSV」，把文件放进 bench/annotation/。" : "中途可以随时导出 CSV 备份。");
    p.append(h, t);
    return;
  }
  if (!state.calibrationDone) {
    h.textContent = "现在：热身（第 1–" + CAL + " 行，不计分）";
    t.textContent = "已标完 " + cal + "/" + CAL + "。这几行用来熟悉页面和规则，不计入结果；对规则的理解有变化时，记在 GUIDE.md 的「规则澄清记录」里。"
      + "标完后点下面的按钮，前 " + CAL + " 行锁定，然后标第 " + (CAL + 1) + "–" + N + " 行。";
    const b = document.createElement("button");
    b.type = "button"; b.className = "primary"; b.textContent = "完成热身"; b.disabled = cal < CAL;
    b.addEventListener("click", finishCalibration);
    p.append(h, t, b);
  } else {
    h.textContent = "现在：正式部分（第 " + (CAL + 1) + "–" + N + " 行）";
    t.textContent = "热身完成于 " + fmt(state.calibrationDone) + "。已标完 " + rep + "/" + (N - CAL) + "。"
      + (rep === N - CAL ? "全部标完了：点右上角「导出 CSV」，把文件放进 bench/annotation/。" : "中途可以随时导出 CSV 备份。");
    p.append(h, t);
  }
}
function showStorage() {
  const s = $("storage");
  s.className = storageOK ? "muted" : "bad";
  s.textContent = storageOK ? "已自动保存在本浏览器" : "浏览器存储不可用：关闭页面会丢失标签，请经常导出";
}
function showExported() {
  $("exported").textContent = state.lastExport
    ? "上次导出 " + fmt(state.lastExport) + (state.dirty ? "，之后有改动" : "") : "还没导出过";
}
function applyMono() {
  $("answer").classList.toggle("mono", !!state.mono);
  $("msg").classList.toggle("mono", !!state.mono);
  $("monoBtn").textContent = state.mono ? "普通字体" : "等宽字体";
}

function go(n) {
  if (!(n >= 1 && n <= N)) return;
  state.cur = n; save(); renderRow();
}
function nextTodo() {
  for (let i = 1; i <= N; i++) {
    const n = (state.cur - 1 + i) % N + 1;
    if (!complete(n) && !locked(n)) { go(n); return; }
  }
  flash(state.calibrationDone || !CAL ? "全部标完了，记得导出 CSV" : "热身的 " + CAL + " 行都标完了，可以点「完成热身」");
}
function finishCalibration() {
  if (!confirm("确认完成热身？前 " + CAL + " 行将锁定。")) return;
  state.calibrationDone = new Date().toISOString();
  save();
  renderRow();
}

function csvCell(v) {
  const s = String(v == null ? "" : v);
  return /[",\r\n]/.test(s) ? '"' + s.replace(/"/g, '""') + '"' : s;
}
function buildCSV() {
  const lines = [["rater", "row", "task", "say_label", "warn", "changed", "comment", "updated"].join(",")];
  for (let n = 1; n <= N; n++) {
    const l = lab(n);
    lines.push([RATER, n, DATA[n - 1].task, l.say_label || "", l.warn || "", l.changed || "", l.comment || "", l.updated || ""]
      .map(csvCell).join(","));
  }
  return lines.join("\r\n") + "\r\n";
}
function stamp(d) {
  const p = x => String(x).padStart(2, "0");
  return "" + d.getFullYear() + p(d.getMonth() + 1) + p(d.getDate()) + "-" + p(d.getHours()) + p(d.getMinutes());
}
function exportCSV(tag) {
  const name = "labels-" + RATER + "-" + (tag ? tag + "-" : "") + stamp(new Date()) + ".csv";
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob(["﻿" + buildCSV()], {type: "text/csv;charset=utf-8"}));
  a.download = name;
  document.body.append(a);
  a.click();
  setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 2000);
  state.lastExport = new Date().toISOString(); state.dirty = false;
  save(); showExported();
  flash("已导出 " + name + "（在浏览器的下载文件夹）");
}
function parseCSV(text) {
  if (text.charCodeAt(0) === 0xFEFF) text = text.slice(1);
  const rows = [];
  let row = [], field = "", q = false;
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (q) {
      if (c === '"') { if (text[i + 1] === '"') { field += '"'; i++; } else q = false; }
      else field += c;
    } else if (c === '"') q = true;
    else if (c === ",") { row.push(field); field = ""; }
    else if (c === "\n") { row.push(field); rows.push(row); row = []; field = ""; }
    else if (c !== "\r") field += c;
  }
  if (field !== "" || row.length) { row.push(field); rows.push(row); }
  return rows;
}
function importCSV(text, fileName) {
  const rows = parseCSV(text);
  if (rows.length < 2) { alert("文件里没有标注行。"); return; }
  const head = rows[0].map(h => h.trim().toLowerCase()), ix = name => head.indexOf(name);
  if (ix("row") < 0) { alert("文件里没有 row 列，不是标注文件。"); return; }
  // the first page and the follow-up page both number their rows from 1: importing one's export into the other would
  // put labels on the wrong answers, so a file whose name does not match this page needs a second confirmation
  const followupFile = /^labels-[^-]+-followup-/.test(fileName || "");
  if (fileName && followupFile !== (FILE_TAG === "followup") && !confirm("文件 " + fileName + (followupFile
      ? " 是补标页面导出的，不属于本页面。" : " 不是补标页面导出的（文件名里没有 followup），不属于本页面。")
      + "两个页面的行号都从 1 开始，导入会把标签放到本页面同号的另一条回答上。仍然导入？")) return;
  const fileRater = ix("rater") >= 0 ? (rows[1][ix("rater")] || "").trim() : "";
  if (fileRater && fileRater !== RATER && !confirm("这个文件属于标注员 " + fileRater + "，本页面是标注员 " + RATER + "。仍然导入？")) return;
  const labels = {};
  let bad = 0, count = 0, later = false;
  for (const r of rows.slice(1)) {
    const n = parseInt(r[ix("row")], 10);
    if (!(n >= 1 && n <= N)) continue;
    const get = name => (ix(name) >= 0 ? (r[ix(name)] || "") : "").trim();
    const l = {say_label: get("say_label").toLowerCase(), warn: get("warn").toLowerCase(), changed: get("changed").toLowerCase(),
               comment: get("comment"), updated: get("updated")};
    const allowed = {};
    for (const [k, , o] of fieldsFor(DATA[n - 1])) allowed[k] = o.map(x => x[0]);
    for (const k of ["say_label", "warn", "changed"]) if (l[k] && !(allowed[k] || []).includes(l[k])) { bad++; l[k] = ""; }
    if (l.say_label || l.warn || l.changed || l.comment) {
      labels[n] = l; count++;
      if (n > CAL && (l.say_label || l.warn || l.changed)) later = true;
    }
  }
  if (!confirm("导入会用文件里的内容替换本页面现有的全部标签。文件里有 " + count + " 行有内容"
      + (bad ? "，" + bad + " 个无效值会被忽略" : "") + "。确定？")) return;
  state.labels = labels;
  state.calibrationDone = later ? (state.calibrationDone || new Date().toISOString()) : null;
  state.dirty = true;
  save(); renderRow(); showExported();
  flash("已导入 " + count + " 行");
}

$("exportBtn").addEventListener("click", () => exportCSV(FILE_TAG));
$("importBtn").addEventListener("click", () => $("importFile").click());
$("importFile").addEventListener("change", e => {
  const file = e.target.files[0];
  if (!file) return;
  file.text().then(t => importCSV(t, file.name));
  e.target.value = "";
});
$("prevBtn").addEventListener("click", () => go(state.cur - 1));
$("nextBtn").addEventListener("click", () => go(state.cur + 1));
$("todoBtn").addEventListener("click", nextTodo);
$("jumpBtn").addEventListener("click", () => go(parseInt($("jump").value, 10)));
$("msgBtn").addEventListener("click", () => {
  const m = $("msg");
  m.classList.toggle("clamp");
  $("msgBtn").textContent = m.classList.contains("clamp") ? "展开全部" : "收起";
});
$("monoBtn").addEventListener("click", () => { state.mono = !state.mono; save(); applyMono(); });
$("lang").addEventListener("change", e => { e.target.blur(); setLang(e.target.value); });
if (HAS_ZH) { $("langBox").hidden = false; $("lang").value = LANGS.includes(state.lang) ? state.lang : "both"; }
$("comment").addEventListener("input", e => {
  entry(state.cur).comment = e.target.value;
  state.dirty = true;
  save(); renderGrid(); showExported();
});
document.addEventListener("keydown", e => {
  if (e.key === "Escape" && dgFull()) { e.preventDefault(); setFull(false); return; }
  const t = e.target;
  if (t && (t.tagName === "TEXTAREA" || t.tagName === "INPUT" || t.tagName === "SELECT")) {
    if (e.key === "Escape") t.blur();
    if (e.key === "Enter" && t.id === "jump") go(parseInt(t.value, 10));
    return;
  }
  if (e.metaKey || e.ctrlKey || e.altKey) return;
  if (HAS_ZH && (e.key === "l" || e.key === "L")) { e.preventDefault(); setLang(LANGS[(LANGS.indexOf(state.lang) + 1) % LANGS.length]); return; }
  if (e.key === "ArrowRight") { e.preventDefault(); go(state.cur + 1); return; }
  if (e.key === "ArrowLeft") { e.preventDefault(); go(state.cur - 1); return; }
  if (e.key === "Enter") { e.preventDefault(); nextTodo(); return; }
  const k = e.key.toLowerCase();
  for (const [field, , opts] of fieldsFor(DATA[state.cur - 1]))
    for (const [value, key] of opts) if (key === k) { e.preventDefault(); setLabel(field, value, false); return; }
});
window.addEventListener("beforeunload", e => { if (!storageOK && state.dirty) { e.preventDefault(); e.returnValue = ""; } });
function setHead() { document.documentElement.style.setProperty("--head", $("head").offsetHeight + "px"); }
window.addEventListener("resize", setHead);

buildGrid(); applyMono(); showStorage(); showExported(); setHead(); renderRow();
</script>
</body>
</html>
'''

if __name__ == "__main__":
    main()
