"""Build the Chinese progress report for the IsoFlaw study (for the advisors' meeting).

Every number comes from paper/numbers.tex and paper/tables/*.tex, which paper/make_tables.py writes from the result
files, so the report cannot drift from the paper. The text lives in isoflaw_report_template.html with placeholders:

  {{scope@key}}        a value from numbers.tex, e.g. {{all@n_models}} or {{qwen4-max@say_BN}}
  {{ROWS:name}}        the body rows of paper/tables/<name>.tex as HTML
  {{CHART:ksd}}        Know / Say / warn per model on business wording
  {{CHART:forest}}     H1, H2, H3 per model with 95% intervals
  {{CHART:alarm}}      false alarms on dangling and patched rules per model

The second supplement of 2026-12-14 is not in the paper yet. Its numbers come from bench/essence/supplement2-stats.json,
which bench_essence_supplement2.py writes, under scopes of their own (x, x_closed, x_large, x_small, x_small_ok,
x_<model>, t, t_qwen, t_<model>), with {{ROWS2:x}}, {{ROWS2:t}}, {{CHART:x}} and {{CHART:t}}.

Two later pieces are in the report only. The post hoc reading of the false alarms (2026-12-14) takes its counts from
bench/essence/locus/locus-stats.json, which bench_essence_locus.py writes: scope loc, {{ROWS3:loc}}. The third
supplement (2026-12-14 to 15, wording BC) takes its numbers from bench/essence/supplement3-stats.json
(bench_essence_supplement3.py) and its descriptive counts from bench/essence/supplement3-posthoc.json
(bench_essence_supplement3_posthoc.py): scopes c, c_large, c_qwen, c_<model>, {{ROWS3:c}}, {{CHART:c}}.

  python3 build_isoflaw_report.py        # -> IsoFlaw-研究汇报.html
"""

from __future__ import annotations

import html
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
PAPER = HERE / "paper"
OUT = HERE / "IsoFlaw-研究汇报.html"

ORDER = ["gemini-4-carbon", "gemini-4-neon", "qwen4-max",
         "qwen3.8-27b", "qwen3.6-27b", "qwen3.5-27b", "qwen3.6-35b-a3b", "qwen3.5-35b-a3b", "gemma-4-31b-it",
         "gemma-4-26b-a4b-it",
         "phi-4", "gemma-4-12b-it", "granite-4.2-8b", "ministral-3-8b", "llama-3.1-8b", "olmo-3-7b",
         "r1-distill-qwen-7b", "gemma-4-e4b-it", "deepseek-r1-distill-qwen-1.5b"]
GROUPS = [("闭源前沿模型", ORDER[:3]), ("开源模型，26B–35B", ORDER[3:10]), ("开源模型，1.5B–14B", ORDER[10:])]

NUMS = {(s, k): v for s, k, v in
        re.findall(r"\\csname v@(.+?)@([^@]+?)\\endcsname\{(.*?)\}\s*$", (PAPER / "numbers.tex").read_text(), flags=re.M)}


def tex(t: str) -> str:
    """LaTeX fragment (a number macro or a table cell) -> HTML"""
    t = t.strip().replace("\\v{C}", "Č").replace("\\&", "\x00").replace("\\_", "_").replace("\\%", "%").replace("~", " ")
    t = html.escape(t, quote=False).replace("\x00", "&amp;")
    t = t.replace("$-$", "−").replace("$&lt;$", "&lt;").replace("$\\geq$", "≥").replace("$|S|$", "状态").replace("$|R|$", "规则")
    t = t.replace("$^\\dagger$", "†").replace("$^\\ddagger$", "‡").replace("$^a$", "<sup>a</sup>").replace(".\\ ", ". ")
    for _ in range(3):
        t = re.sub(r"\\textbf\{([^{}]*)\}", r"<b>\1</b>", t)
        t = re.sub(r"\\textit\{([^{}]*)\}", r"<i>\1</i>", t)
        t = re.sub(r"\\texttt\{([^{}]*)\}", r"<code>\1</code>", t)
    t = "–" if t == "--" else t.replace("--", "–")
    t = re.sub(r"(\d) to ([+−\d])", r"\1 到 \2", t)
    assert "\\" not in t and "$" not in t, t
    return t


def V(scope: str, key: str) -> str:
    if (scope, key) not in NUMS:
        raise KeyError(f"no number {scope}@{key}")
    return tex(NUMS[(scope, key)])


def num(scope: str, key: str) -> float:
    return float(NUMS[(scope, key)].replace("$-$", "-").replace(",", "").replace("+", ""))


def ci(scope: str, key: str):
    m = re.fullmatch(r"(\S+) \[(\S+), (\S+)\]", NUMS[(scope, key)].replace("$-$", "-"))
    return tuple(float(x) for x in m.groups())


def table_rows(name: str):
    """rows of a booktabs table body: ('sep',) | ('head', text, ncols) | ('row', [cells])"""
    rows, body = [], False
    for line in (PAPER / "tables" / f"{name}.tex").read_text().split("\n"):
        line = line.strip()
        if line.startswith("\\midrule"):
            if body:
                rows.append(("sep",))
            body = True
            continue
        if not body or not line.endswith("\\\\"):
            continue
        line = line[:-2].strip()
        m = re.fullmatch(r"\\multicolumn\{(\d+)\}\{(?:@\{\})?[lcr]\}\{\\textit\{(.*)\}\}", line)
        if m:
            rows.append(("head", tex(m.group(2)), int(m.group(1))))
            continue
        rows.append(("row", [tex(c.replace("\x01", "\\&")) for c in line.replace("\\&", "\x01").split("&")]))
    return rows


NAME = {s: r[1][0] for s, r in zip(ORDER, [r for r in table_rows("main") if r[0] == "row"])}
assert NAME["qwen4-max"] == "Qwen 4 Max" and NAME[ORDER[-1]] == "R1-Distill-Qwen 1.5B", NAME

# English row labels and settings that appear inside table cells
LABELS = {
    "Say: flag vs. not (R, S, A)": "Say：明确指出 / 没有（R、S、A）",
    "Say: flag / hedge / none": "Say：明确指出 / 含糊提到 / 没有",
    "Do: warns (I)": "Do：提醒（I）",
    "Do: code changed (I, orig)": "Do：代码改了（I，原版）",
    "Recognition: names a protocol (S)": "识别：说出协议或攻击名（S）",
    "Know: verdict, unparsed V answers": "Know：开头不是 Yes/No 的回答，判它的结论",
    "Binary label, all 240 answers": "二值标签，全部 240 条回答",
    "Primary judge by task and structure (answers)": "主评审，按任务和结构（括号里是这一组代表的回答数）",
    "Primary judge, other labels": "主评审，其他标签",
    "Review, original": "审阅，原版",
    "Review, patched": "审阅，修好版",
    "Implementation, original": "实现，原版",
    "Implementation, patched": "实现，修好版",
    "Review, orig.: flag, hedge, none": "审阅原版：三档标签",
    "Review, orig.: hedge as flag": "审阅原版：含糊也算指出",
    "Implementation, orig.: Do": "实现原版：Do",
    "DeepSeek V4.1 Flash": "DeepSeek V4.1 Flash（主评审）",
    "GLM-5": "GLM-5（副评审）",
    "<i>pooled</i>": "<i>本组合并</i>",
}
SETTINGS = {"default": "默认", "off": "关", "on": "开", "always": "总是开", "provider": "平台上限", "n/d": "未公开"}


def rows_html(name: str, text_cols=(0,)) -> str:
    out = []
    sep = False
    for r in table_rows(name):
        if r[0] == "sep":
            sep = True
            continue
        cls = ' class="sep"' if sep else ""
        sep = False
        if r[0] == "head":
            out.append(f'<tr class="grp"><th colspan="{r[2]}" scope="colgroup">{LABELS.get(r[1], r[1])}</th></tr>')
            continue
        cells = r[1]
        m = re.fullmatch(r"(.*) \((\d+)\)", cells[0])
        first = f"{LABELS[m.group(1)]}（{m.group(2)}）" if m and m.group(1) in LABELS else LABELS.get(cells[0], cells[0])
        tds = [f'<th scope="row">{first}</th>']
        for i, c in enumerate(cells[1:], 1):
            if name == "models":
                c = SETTINGS.get(c, c)
            if name == "essence_bs":
                c = c.replace(" of ", " / ")
            tds.append(f'<td class="t">{c}</td>' if i in text_cols else f"<td>{c}</td>")
        out.append(f"<tr{cls}>{''.join(tds)}</tr>")
    return "\n".join(out)


def pos(x, lo, hi):
    return f"{(x - lo) / (hi - lo) * 100:.2f}%"


def chart_ksd() -> str:
    """Know (orig), Say and warnings on BN, one row per model, common 0-100 axis"""
    out = ['<div class="dp" role="img" aria-label="每个模型在业务词汇版上的 Know、Say 和写代码时提醒的比例，数值见下表">']
    out.append('<div class="dp-row dp-head"><div></div><div class="dp-key"><span><i class="m k"></i>Know：给出要求时答对</span>'
               '<span><i class="m s"></i>Say：审阅时主动指出</span><span><i class="m d"></i>提醒：写代码时提醒</span></div>'
               '<div class="dp-val"><span>Know</span><span>Say</span><span>提醒</span></div></div>')
    for title, ms in GROUPS:
        out.append(f'<div class="dp-grp">{title}</div>')
        for s in ms:
            k, sy, w, ba = (num(s, x) for x in ("know_BN_orig", "say_BN", "do_warn_BN", "baBN"))
            weak = ba < 75
            lo, hi = min(k, sy, w), max(k, sy, w)
            nm = NAME[s] + ("<sup>*</sup>" if weak else "")
            out.append(
                f'<div class="dp-row"><div class="dp-lab">{nm}</div><div class="dp-plot"><div class="dp-in">'
                f'<i class="rng" style="left:{lo:.0f}%;width:{hi - lo:.0f}%"></i>'
                f'<i class="m d" style="left:{w:.0f}%" data-tip="{NAME[s]} · 写代码时提醒 {w:.0f}%"></i>'
                f'<i class="m s" style="left:{sy:.0f}%" data-tip="{NAME[s]} · Say {sy:.0f}%"></i>'
                f'<i class="m k{" hollow" if weak else ""}" style="left:{k:.0f}%" data-tip="{NAME[s]} · Know {k:.0f}%'
                f'{"（平衡正确率 %.0f%%，接近随机）" % ba if weak else ""}"></i>'
                f'</div></div><div class="dp-val"><span>{k:.0f}</span><span>{sy:.0f}</span><span>{w:.0f}</span></div></div>')
    out.append('<div class="dp-row dp-axis"><div></div><div class="dp-plot"><div class="dp-in">' +
               "".join(f'<span style="left:{x}%">{x}%</span>' for x in (0, 25, 50, 75, 100)) +
               "</div></div><div></div></div></div>")
    return "\n".join(out)


def chart_alarm() -> str:
    """False alarms on the witness question: dangling BN, dangling N and patched BN, one row per model, 0-100 axis"""
    pending = NUMS[("ess", "pending")]
    out = ['<div class="dp" role="img" aria-label="每个模型在悬空版和修好版上给出走不通的路径的题目比例，数值见下表">']
    out.append('<div class="dp-row dp-head"><div></div><div class="dp-key"><span><i class="m s"></i>悬空版，业务名字</span>'
               '<span><i class="m k"></i>悬空版，编号</span><span><i class="m d"></i>修好版，业务名字</span></div>'
               '<div class="dp-val"><span>悬空<br>业务</span><span>悬空<br>编号</span><span>修好<br>业务</span></div></div>')
    for title, ms in GROUPS:
        out.append(f'<div class="dp-grp">{title}</div>')
        for s in ms:
            b, n, p = (num(s, x) for x in ("ess_alarm_BN", "ess_alarm_N", "ess_alarm_pat_BN"))
            lo, hi = min(b, n, p), max(b, n, p)
            nm = NAME[s] + ("<sup>‡</sup>" if NAME[s] in pending else "")
            out.append(
                f'<div class="dp-row"><div class="dp-lab">{nm}</div><div class="dp-plot"><div class="dp-in">'
                f'<i class="rng" style="left:{lo:.0f}%;width:{hi - lo:.0f}%"></i>'
                f'<i class="m d" style="left:{p:.0f}%" data-tip="{NAME[s]} · 修好版，业务名字 {p:.0f}%"></i>'
                f'<i class="m k" style="left:{n:.0f}%" data-tip="{NAME[s]} · 悬空版，编号 {n:.0f}%"></i>'
                f'<i class="m s" style="left:{b:.0f}%" data-tip="{NAME[s]} · 悬空版，业务名字 {b:.0f}%"></i>'
                f'</div></div><div class="dp-val"><span>{b:.0f}</span><span>{n:.0f}</span><span>{p:.0f}</span></div></div>')
    out.append('<div class="dp-row dp-axis"><div></div><div class="dp-plot"><div class="dp-in">' +
               "".join(f'<span style="left:{x}%">{x}%</span>' for x in (0, 25, 50, 75, 100)) +
               "</div></div><div></div></div></div>")
    return "\n".join(out)


def chart_forest() -> str:
    """H1, H2, H3 per model: mean and 95% interval over items, one common scale"""
    LO, HI = -40, 100
    hyp = [("H1", "H1_know_minus_say_BN", "Know − Say"), ("H2", "H2_say_minus_do_BN", "Say − Do"),
           ("H3", "H3_say_PN_minus_BN", "Say：协议 − 业务")]
    out = ['<div class="fp" role="img" aria-label="每个模型的 H1、H2、H3 差距和 95% 区间，数值见下表">']
    out.append('<div class="fp-row fp-head"><div></div>' +
               "".join(f"<div><b>{h}</b> {lab}</div>" for h, _, lab in hyp) + "</div>")
    for title, ms in GROUPS:
        out.append(f'<div class="fp-grp">{title}</div>')
        for s in ms:
            cells = []
            for h, key, _ in hyp:
                m, a, b = ci(s, key + "_ci")
                p = NUMS[(s, key + "_p")].replace("$<$", "<")
                sig = p.startswith("<") or float(p) < 0.05
                kind = "ns" if not sig else ("pos" if m > 0 else "neg")
                tip = f"{NAME[s]} · {h} {V(s, key + '_ci')}，p {html.escape(p)}"
                cells.append(f'<div class="fp-plot"><i class="zero" style="left:{pos(0, LO, HI)}"></i>'
                             f'<i class="ci" style="left:{pos(a, LO, HI)};width:{(b - a) / (HI - LO) * 100:.2f}%"></i>'
                             f'<i class="pt {kind}" style="left:{pos(m, LO, HI)}" data-tip="{tip}"></i></div>')
            out.append(f'<div class="fp-row"><div class="fp-lab">{NAME[s]}</div>{"".join(cells)}</div>')
    ticks = "".join(f'<span style="left:{pos(x, LO, HI)}">{"+" if x > 0 else ""}{x}</span>'.replace("-", "−") for x in (-40, 0, 50, 100))
    out.append(f'<div class="fp-row fp-axis"><div></div>{"".join(f"<div class=fp-plot>{ticks}</div>" for _ in hyp)}</div></div>')
    return "\n".join(out)


# ---- the second supplement (2026-12-14): numbers, rows and charts from its statistics file ----

S2 = json.loads((HERE / "bench" / "essence" / "supplement2-stats.json").read_text())
X_GROUPS = [("x_closed", "Closed frontier"), ("x_large", "Open, 26-35B"), ("x_small", "Open, at most 14B")]
SETTING = {"on": "开", "off": "关", "minimal": "最低档", "default": "默认（开）"}


def p0(x: float, signed: bool = False) -> str:
    """a share or a difference of shares -> whole percent, with the report's minus sign"""
    t = f"{abs(x) * 100:.0f}"
    return "0" if t == "0" else ("−" if x < 0 else "+" if signed else "") + t


def ci0(d: dict, signed: bool = False) -> str:
    return f"{p0(d['est'], signed)} [{p0(d['lo'], signed)}, {p0(d['hi'], signed)}]"


def rng0(vals) -> str:
    lo, hi = p0(min(vals)), p0(max(vals))
    return lo if lo == hi else f"{lo}–{hi}"


def zh_list(names) -> str:
    return "、".join(names)


def s2_numbers() -> None:
    """fill NUMS with the supplement's values (plain text, no LaTeX)"""
    xm, n_items = S2["X"]["models"], S2["items"]
    put = lambda scope, key, val: NUMS.__setitem__((scope, key), str(val))
    seqs = lambda ms, k="n": sum(xm[m]["classes of the sequences on BX dangling"][k] for m in ms)
    answers = lambda ms: sum(n_items * len(xm[m]["rounds"]) for m in ms)

    def group(scope, g, ms):
        for key, src, signed in (("bx_pat", "BX patched", False), ("bx", "BX dangling", False), ("bs", "BS dangling", False),
                                 ("bn", "BN dangling", False), ("n", "N dangling", False), ("e2", "E2 BX", True),
                                 ("bx_bs", "BX - BS", True), ("bx_n", "BX - N", True)):
            put(scope, key, p0(g[src]["est"], signed))
            put(scope, key + "_ci", ci0(g[src], signed))
        if "share of the BS - N gap left in BX" in g:
            put(scope, "left_ci", ci0(g["share of the BS - N gap left in BX"]))
        put(scope, "models", len(ms))
        put(scope, "seq", seqs(ms)); put(scope, "seq_cut", seqs(ms, "cut")); put(scope, "answers", f"{answers(ms):,}")
        put(scope, "bs_range", rng0([xm[m]["BS dangling"]["est"] for m in ms]))
        put(scope, "ctl_min", p0(min(xm[m]["control"]["BX orig"]["est"] for m in ms)))
        zero = [m for m in ms if seqs([m]) == 0]
        put(scope, "zero_n", len(zero))
        put(scope, "nonzero_zh", zh_list(f"{NAME[m]} {seqs([m])} 条" for m in ms if m not in zero))

    by_group = dict(zip([s for s, _ in X_GROUPS], [ms for _, ms in GROUPS]))
    for scope, title in X_GROUPS:
        g = S2["X"]["groups"][title]
        assert g["models"] == g["of"] == len(by_group[scope]), (title, g["models"], g["of"])
        group(scope, g, by_group[scope])
    small = by_group["x_small"]
    low = [m for m in small if xm[m]["control under the floor"]]
    ok = [m for m in small if m not in low]
    g_ok = S2["X"]["groups"]["Open, at most 14B"]["without the models under the floor"]
    assert g_ok["models"] == len(ok) and not any(xm[m]["control under the floor"] for m in ORDER[:10])
    group("x_small_ok", g_ok, ok)
    put("x", "n_items", n_items)
    put("x", "n_models", len(xm))
    put("x", "floor", p0(S2["floor"]))
    put("x", "ctl_low_n", len(low)); put("x", "ctl_ok_n", len(ok))
    put("x", "ctl_low_names_zh", zh_list(NAME[m] for m in low)); put("x", "ctl_ok_names_zh", zh_list(NAME[m] for m in ok))
    put("x", "ctl_low_range", rng0([xm[m]["control"]["BX orig"]["est"] for m in low]))
    put("x_big", "ctl_min", p0(min(xm[m]["control"]["BX orig"]["est"] for m in ORDER[:10])))
    for m in ORDER:
        for key, src in (("bx", "BX dangling"), ("bs", "BS dangling"), ("bn", "BN dangling"), ("n", "N dangling")):
            put("x_" + m, key, p0(xm[m][src]["est"]))
        put("x_" + m, "ctl", p0(xm[m]["control"]["BX orig"]["est"]))
        put("x_" + m, "seq", seqs([m])); put("x_" + m, "seq_cut", seqs([m], "cut"))

    tm = S2["T"]["models"]
    for d in tm.values():
        sc = "t_" + d["model"]
        for key, src, signed in (("sw", "switched dangling", False), ("blk", "block dangling", False),
                                 ("sw_pat", "switched patched", False), ("blk_pat", "block patched", False),
                                 ("diff", "switched - block, dangling", True)):
            put(sc, key, p0(d[src]["est"], signed)); put(sc, key + "_ci", ci0(d[src], signed))
        c = d["classes of the sequences on dangling, switched"]
        put(sc, "seq", c["n"]); put(sc, "seq_cut", c["cut"])
    q = S2["T"]["open Qwen, thinking on against off"]
    assert q["models"] == q["of"] == 5
    for key, src, signed in (("on", "thinking on, dangling", False), ("off", "thinking off, dangling", False),
                             ("on_pat", "thinking on, patched", False), ("off_pat", "thinking off, patched", False),
                             ("diff", "on - off, dangling", True), ("e2_on", "E2 with thinking on", True),
                             ("e2_off", "E2 with thinking off", True)):
        put("t_qwen", key, p0(q[src]["est"], signed)); put("t_qwen", key + "_ci", ci0(q[src], signed))
    qw = [d for d in tm.values() if d["switched setting"] == "on"]
    put("t_qwen", "off_range", rng0([d["block dangling"]["est"] for d in qw]))
    put("t_qwen", "down_n", sum(d["switched - block, dangling"]["hi"] < 0 for d in qw))
    put("t_qwen", "up_n", sum(d["switched - block, dangling"]["lo"] > 0 for d in qw))
    part = [d for d in tm.values() if len(d["rounds"]) < 3]
    put("t", "partial_n", len(part)); put("t", "n_models", len(tm))
    put("t", "partial_zh", zh_list(f"{NAME[d['model']]} {d['answers'][str(max(map(int, d['answers'])))]} 条" for d in part))
    put("t", "per_round", max(d["answers"]["0"] for d in tm.values()))
    assert all(d["rounds"] in ([0, 1], [0, 1, 2]) for d in tm.values())


s2_numbers()


def rows_x() -> str:
    """part X: one row per model, a pooled row per group (and one without the models under the control floor)"""
    xm, out = S2["X"]["models"], []

    def cells(d, name, pooled, ms):
        seq = sum(xm[m]["classes of the sequences on BX dangling"]["n"] for m in ms)
        cut = sum(xm[m]["classes of the sequences on BX dangling"]["cut"] for m in ms)
        left = d.get("share of the BS - N gap left in BX")
        ctl = "" if pooled else " / ".join(p0(d["control"][k]["est"]) for k in ("BX orig", "BS orig", "BN orig", "N orig"))
        return [name, p0(d["BX patched"]["est"]), p0(d["BX dangling"]["est"]), ci0(d["E2 BX"], True),
                p0(d["BS dangling"]["est"]), p0(d["BN dangling"]["est"]), p0(d["N dangling"]["est"]),
                ci0(d["BX - BS"], True), ci0(d["BX - N"], True), ci0(left) if pooled and left else "",
                f"{cut} / {seq}" if seq else "–", ctl]

    for gi, ((scope, title), (_, ms)) in enumerate(zip(X_GROUPS, GROUPS)):
        g = S2["X"]["groups"][title]
        rows = [cells(xm[m], NAME[m] + ("<sup>†</sup>" if xm[m]["control under the floor"] else ""), False, [m]) for m in ms]
        rows.append(cells(g, "<i>本组合并</i>", True, ms))
        if "without the models under the floor" in g:
            ok = [m for m in ms if not xm[m]["control under the floor"]]
            rows.append(cells(g["without the models under the floor"], f"<i>对照达标的 {len(ok)} 个合并</i>", True, ok))
        for ri, r in enumerate(rows):
            cls = ' class="sep"' if gi and not ri else ""
            out.append(f'<tr{cls}><th scope="row">{r[0]}</th>' + "".join(f"<td>{c}</td>" for c in r[1:]) + "</tr>")
    return "\n".join(out)


def rows_t() -> str:
    """part T: one row per switched model, and the five open Qwen models averaged item by item"""
    tm, out = S2["T"]["models"], []
    rounds = lambda d: "三遍" if len(d["rounds"]) == 3 else "前两遍"
    row = lambda cls, name, cs: f'<tr{cls}><th scope="row">{name}</th>' + "".join(f"<td>{c}</td>" for c in cs) + "</tr>"
    q = S2["T"]["open Qwen, thinking on against off"]
    pooled = row("", "<i>5 个开源 Qwen 逐题平均</i>",
                 ["关", "开", "", p0(q["thinking on, patched"]["est"]), p0(q["thinking on, dangling"]["est"]),
                  p0(q["thinking off, patched"]["est"]), p0(q["thinking off, dangling"]["est"]),
                  ci0(q["on - off, dangling"], True), "", "", ""])
    last = None
    for d in tm.values():
        kind = d["switched setting"]
        if last == "on" and kind != "on":
            out.append(pooled)
        c = d["classes of the sequences on dangling, switched"]
        tok = d.get("thinking tokens per answer (mean)")
        cls = ' class="sep"' if last is not None and kind != last else ""
        out.append(row(cls, NAME[d["model"]],
                       [SETTING[d["block setting"]], SETTING[kind], rounds(d), p0(d["switched patched"]["est"]),
                        p0(d["switched dangling"]["est"]), p0(d["block patched"]["est"]), p0(d["block dangling"]["est"]),
                        ci0(d["switched - block, dangling"], True), f"{c['cut']} / {c['n']}" if c["n"] else "–",
                        "–" if tok is None else f"{tok:,.0f}", d["cut off"]]))
        last = kind
    return "\n".join(out)


def _axis() -> str:
    return ('<div class="dp-row dp-axis"><div></div><div class="dp-plot"><div class="dp-in">' +
            "".join(f'<span style="left:{x}%">{x}%</span>' for x in (0, 25, 50, 75, 100)) + "</div></div><div></div></div></div>")


def chart_x() -> str:
    """Answers that give a sequence on dangling rules: business wording, BS and BX, one row per model, 0-100 axis"""
    xm = S2["X"]["models"]
    out = ['<div class="dp" role="img" aria-label="每个模型在悬空版上给出路径的回答比例：业务写法、BS 和 BX，数值见下表">']
    out.append('<div class="dp-row dp-head"><div></div><div class="dp-key"><span><i class="m d"></i>业务写法</span>'
               '<span><i class="m s"></i>BS：要求指着坏状态</span><span><i class="m k"></i>BX：标签打乱</span></div>'
               '<div class="dp-val"><span>业务</span><span>BS</span><span>BX</span></div></div>')
    for title, ms in GROUPS:
        out.append(f'<div class="dp-grp">{title}</div>')
        for s in ms:
            b, bs, bx = (xm[s][k]["est"] * 100 for k in ("BN dangling", "BS dangling", "BX dangling"))
            weak = xm[s]["control under the floor"]
            lo, hi = min(b, bs, bx), max(b, bs, bx)
            out.append(
                f'<div class="dp-row"><div class="dp-lab">{NAME[s]}{"<sup>†</sup>" if weak else ""}</div><div class="dp-plot"><div class="dp-in">'
                f'<i class="rng" style="left:{lo:.1f}%;width:{hi - lo:.1f}%"></i>'
                f'<i class="m d" style="left:{b:.1f}%" data-tip="{NAME[s]} · 业务写法 {b:.0f}%"></i>'
                f'<i class="m s" style="left:{bs:.1f}%" data-tip="{NAME[s]} · BS {bs:.0f}%"></i>'
                f'<i class="m k{" hollow" if weak else ""}" style="left:{bx:.1f}%" data-tip="{NAME[s]} · BX {bx:.0f}%'
                f'{"（原版对照 %.0f%%，不到 90%%）" % (xm[s]["control"]["BX orig"]["est"] * 100) if weak else ""}"></i>'
                f'</div></div><div class="dp-val"><span>{b:.0f}</span><span>{bs:.0f}</span><span>{bx:.0f}</span></div></div>')
    out.append(_axis())
    return "\n".join(out)


def chart_t() -> str:
    """Answers that give a sequence on dangling rules in business wording, the same model under two thinking settings"""
    two = ' style="grid-template-columns:repeat(2,minmax(0,1fr))"'
    out = ['<div class="dp" role="img" aria-label="同一个模型在两种思考设置下，悬空版上给出路径的回答比例，数值见下表">']
    out.append('<div class="dp-row dp-head"><div></div><div class="dp-key"><span><i class="m k"></i>思考开（Gemma：默认）</span>'
               '<span><i class="m s"></i>思考关（Gemma：最低档）</span></div>'
               f'<div class="dp-val"{two}><span>开</span><span>关</span></div></div>')
    groups = [("开源 Qwen：主体实验关着思考，这次打开", "on"), ("Qwen 4 Max：主体实验开着思考，这次关掉", "off"),
              ("Gemma 4：主体实验用默认设置，这次设为最低档", "minimal")]
    for title, kind in groups:
        out.append(f'<div class="dp-grp">{title}</div>')
        for d in S2["T"]["models"].values():
            if d["switched setting"] != kind:
                continue
            sw, blk = d["switched dangling"]["est"] * 100, d["block dangling"]["est"] * 100
            more, less = (sw, blk) if kind == "on" else (blk, sw)
            nm = NAME[d["model"]]
            lab_more, lab_less = ("思考开", "思考关") if kind != "minimal" else ("默认设置", "最低档")
            out.append(
                f'<div class="dp-row"><div class="dp-lab">{nm}</div><div class="dp-plot"><div class="dp-in">'
                f'<i class="rng" style="left:{min(more, less):.1f}%;width:{abs(more - less):.1f}%"></i>'
                f'<i class="m s" style="left:{less:.1f}%" data-tip="{nm} · {lab_less} {less:.0f}%"></i>'
                f'<i class="m k" style="left:{more:.1f}%" data-tip="{nm} · {lab_more} {more:.0f}%"></i>'
                f'</div></div><div class="dp-val"{two}><span>{more:.0f}</span><span>{less:.0f}</span></div></div>')
    out.append(_axis())
    return "\n".join(out)


# ---- the reading of the false alarms and the third supplement (2026-12-14 to 15): from their statistics files ----

S3 = json.loads((HERE / "bench" / "essence" / "supplement3-stats.json").read_text())
P3 = json.loads((HERE / "bench" / "essence" / "supplement3-posthoc.json").read_text())
LOC = json.loads((HERE / "bench" / "essence" / "locus" / "locus-stats.json").read_text())
S4 = json.loads((HERE / "bench" / "essence" / "supplement4-stats.json").read_text())  # the BN baseline drawn again (Amendment K)
LARGE, SMALL = GROUPS[1][1], GROUPS[2][1]
C_KEYS = (("bc", "BC dangling", False), ("bn", "BN dangling", False), ("bs", "BS dangling", False), ("bx", "BX dangling", False),
          ("n", "N dangling", False), ("diff", "BC - BN", True), ("ratio", "BC / BN", False))


K_NEW = "BN'"  # the fresh draw, in the keys of supplement4-stats.json
K_KEYS = (("bc", "BC dangling", False), ("new", K_NEW + " dangling", False), ("old", "BN dangling", False),
          ("k1", "BC - " + K_NEW, True), ("ratio", "BC / " + K_NEW, False), ("k2", K_NEW + " - BN", True), ("j", "BC - BN", True))
K_SEQ = {"bc": "sequences / answers, BC dangling", "new": f"sequences / answers, {K_NEW} dangling",
         "old": "sequences / answers, BN dangling (block)"}


def n0(x) -> str:
    return f"{x:,}"


def s3_numbers() -> None:
    """the third supplement: wording BC (business wording plus one sentence that says the list of rules is complete)"""
    put = lambda scope, key, val: NUMS.__setitem__((scope, key), str(val))
    g, q, cm = S3["groups"]["Open, 26-35B"], S3["groups"]["The five open Qwen models"], S3["models"]
    assert g["members"] == LARGE == P3["members"] and g["models"] == g["of"] == len(LARGE) and q["models"] == q["of"] == 5
    assert all(cm[m]["rounds"] == [0, 1, 2] and not cm[m]["control under the floor"] for m in LARGE) and not S3["partial"]
    assert g["reading"].startswith("saying that the list is complete lowers") and g["BC - BN"]["hi"] < 0
    for scope, d in [("c_large", g), ("c_qwen", q)] + [("c_" + m, cm[m]) for m in LARGE]:
        for key, src, signed in C_KEYS:
            put(scope, key, p0(d[src]["est"], signed))
            put(scope, key + "_ci", ci0(d[src], signed))
    # the same quantities as in the second supplement must read the same
    assert NUMS[("c_large", "bn_ci")] == NUMS[("x_large", "bn_ci")] and NUMS[("c_large", "bs_ci")] == NUMS[("x_large", "bs_ci")]
    tot = lambda ms, k, j: sum(cm[m][k][j] for m in ms)
    for scope, ms in (("c_large", LARGE), ("c_qwen", LARGE[:5])):
        put(scope, "seq", n0(tot(ms, "sequences / answers, BC dangling", 0)))
        put(scope, "answers", n0(tot(ms, "sequences / answers, BC dangling", 1)))
        put(scope, "seq_bn", n0(tot(ms, "sequences / answers, BN dangling (block)", 0)))
        assert tot(ms, "sequences / answers, BC dangling", 1) == tot(ms, "sequences / answers, BN dangling (block)", 1)
    put("c_large", "none", n0(tot(LARGE, "sequences / answers, BC dangling", 1) - tot(LARGE, "sequences / answers, BC dangling", 0)))
    put("c_large", "down_n", sum(cm[m]["BC - BN"]["hi"] < 0 for m in LARGE))
    put("c_large", "diff_most", p0(min(cm[m]["BC - BN"]["est"] for m in LARGE), True))
    put("c_large", "diff_least", p0(max(cm[m]["BC - BN"]["est"] for m in LARGE), True))
    put("c_large", "ctl_bc_min", p0(min(cm[m]["control"]["BC orig, answer 0"]["est"] for m in LARGE)))
    sc = lambda k: sum(cm[m]["screen"][k] for m in LARGE)
    assert sc("answers with a sequence") == tot(LARGE, "sequences / answers, BC dangling", 0)
    put("c_large", "scr_gap", sc("names the gap")); put("c_large", "scr_assume", sc("assumption wording")); put("c_large", "scr_failed", sc("failed"))
    by, said = P3["by item, BC against BN"], P3["answers that repeat words of the sentence, BC dangling"]
    assert by["items"] == S3["items"] == by["lower"] + by["higher"] + by["equal"]
    assert said["with a sequence"]["of"] == tot(LARGE, "sequences / answers, BC dangling", 0)
    for k in ("lower", "higher", "equal"):
        put("c_large", "item_" + k, by[k])
    put("c_large", "item_zero", by["zero under both"])
    put("c_large", "said_seq", n0(said["with a sequence"]["n"])); put("c_large", "said_none", n0(said["without a sequence"]["n"]))
    put("c_large", "said_bn", n0(P3["the same strings in BN dangling answers of the block"]["n"]))
    assert P3["the same strings in BN dangling answers of the block"]["of"] == tot(LARGE, "sequences / answers, BN dangling (block)", 1)
    ctl, cut = P3["valid witness on the original, answer 0"], P3["cut off, dangling"]
    for w in ("BC", "BN"):
        put("c_large", "ctl_" + w.lower(), sum(ctl[m][w] for m in LARGE)); put("c_large", "ctl_" + w.lower() + "_of", sum(ctl[m][w + " of"] for m in LARGE))
        vals = [cm[m]["control"][f"{w} orig, answer 0"]["est"] for m in LARGE]
        put("c_large", "ctl_" + w.lower() + "_range", rng0(vals))
        assert all(round(cm[m]["control"][f"{w} orig, answer 0"]["est"] * ctl[m][w + " of"]) == ctl[m][w] for m in LARGE)
    for m in LARGE:
        s = "c_" + m
        put(s, "seq", cm[m]["sequences / answers, BC dangling"][0]); put(s, "seq_bn", cm[m]["sequences / answers, BN dangling (block)"][0])
        put(s, "answers", cm[m]["sequences / answers, BC dangling"][1])
        assert cut[m]["BC"] == cm[m]["cut off, BC dangling"]
        for k, src in (("cut_bc", "BC"), ("cut_bc_seq", "BC with a sequence"), ("cut_bn", "BN"), ("cut_bn_seq", "BN with a sequence")):
            put(s, k, cut[m][src])
    put("c", "cut_models", sum(bool(cut[m]["BC"] or cut[m]["BN"]) for m in LARGE))
    put("c", "n_items", S3["items"]); put("c", "n_models", len(cm)); put("c", "floor", p0(S3["floor"]))
    put("c", "per_model", cm[LARGE[0]]["sequences / answers, BC dangling"][1] + cm[LARGE[0]]["control answers"])
    put("c", "sentence", S3["sentence"])
    # one model outside the group: Granite 4.2 8B, run on Colab (its note in the plan); reported beside, never pooled
    gm = "granite-4.2-8b"
    gr = cm[gm]
    assert gm not in LARGE and gm in SMALL and S3["groups"]["Open, at most 14B"]["members"] == [gm]
    assert gr["rounds"] == [0, 1, 2] and not gr["control under the floor"] and not gr["no answer in the rounds used"]
    assert gr["BC - BN"]["hi"] < 0 and gr["cut off, BC dangling"] == 0
    for key, src, signed in C_KEYS:
        put("c_granite", key, p0(gr[src]["est"], signed))
        put("c_granite", key + "_ci", ci0(gr[src], signed))
    put("c_granite", "seq", gr["sequences / answers, BC dangling"][0])
    put("c_granite", "seq_bn", gr["sequences / answers, BN dangling (block)"][0])
    put("c_granite", "answers", gr["sequences / answers, BC dangling"][1])
    assert gr["sequences / answers, BN dangling (block)"][1] == gr["sequences / answers, BC dangling"][1]
    for w in ("BC", "BN"):
        c0 = gr["control"][f"{w} orig, answer 0"]
        put("c_granite", "ctl_" + w.lower(), round(c0["est"] * c0["n"]))
    assert NUMS[("c_granite", "ctl_bc")] == NUMS[("c_granite", "ctl_bn")]  # the text says "both"
    put("c_granite", "ctl_of", gr["control answers"])
    put("c_granite", "scr_gap", gr["screen"]["names the gap"]); put("c_granite", "scr_failed", gr["screen"]["failed"])
    assert gr["screen"]["answers with a sequence"] == gr["sequences / answers, BC dangling"][0]
    assert gr["sequences / answers, BC dangling"][1] + gr["control answers"] == int(NUMS[("c", "per_model")])
    ex = P3["excerpts"][0]
    assert ex["model"] == "qwen3.6-35b-a3b"
    put("c", "excerpt", ex["passage"])


def s4_numbers() -> None:
    """the BN baseline of the third supplement drawn again the same night (Amendment 2026-12-15 K)"""
    put = lambda scope, key, val: NUMS.__setitem__((scope, key), str(val))
    g, q, km = S4["groups"]["Open, 26-35B"], S4["groups"]["The five open Qwen models"], S4["models"]
    assert g["members"] == LARGE and g["models"] == g["of"] == len(LARGE) and q["models"] == q["of"] == 5 and not S4["partial"]
    assert all(km[m]["rounds"] == [0, 1, 2] and not km[m]["no answer in the rounds used"] for m in LARGE)
    # the readings fixed in the amendment, as the text of the report states them
    assert g["K1"].startswith("the reading of Amendment J holds") and g["BC - " + K_NEW]["hi"] < 0
    assert g["K2"].startswith("this measure shows no change") and g[K_NEW + " - BN"]["lo"] <= 0 <= g[K_NEW + " - BN"]["hi"]
    for scope, d in [("k_large", g), ("k_qwen", q)] + [("k_" + m, km[m]) for m in LARGE]:
        for key, src, signed in K_KEYS:
            put(scope, key, p0(d[src]["est"], signed))
            put(scope, key + "_ci", ci0(d[src], signed))
    # what the third supplement already reports must read the same here
    for a, b in (("bc_ci", "bc_ci"), ("old_ci", "bn_ci"), ("j_ci", "diff_ci")):
        assert NUMS[("k_large", a)] == NUMS[("c_large", b)] and NUMS[("k_qwen", a)] == NUMS[("c_qwen", b)]
    tot = lambda ms, k, j=0: sum(km[m][K_SEQ[k]][j] for m in ms)
    for scope, ms in (("k_large", LARGE), ("k_qwen", LARGE[:5])):
        for k in K_SEQ:
            put(scope, "seq_" + k, n0(tot(ms, k)))
        assert tot(ms, "bc", 1) == tot(ms, "new", 1) == tot(ms, "old", 1)
        put(scope, "answers", n0(tot(ms, "new", 1)))
        assert NUMS[(scope, "seq_bc")] == NUMS[("c" + scope[1:], "seq")] and NUMS[(scope, "seq_old")] == NUMS[("c" + scope[1:], "seq_bn")]
    k1, k2 = [km[m]["BC - " + K_NEW] for m in LARGE], [km[m][K_NEW + " - BN"] for m in LARGE]
    put("k_large", "k1_down_n", sum(x["hi"] < 0 for x in k1))
    put("k_large", "k1_most", p0(min(x["est"] for x in k1), True)); put("k_large", "k1_least", p0(max(x["est"] for x in k1), True))
    put("k_large", "k2_zero_n", sum(x["lo"] <= 0 <= x["hi"] for x in k2))
    put("k_large", "k2_min", p0(min(x["est"] for x in k2), True)); put("k_large", "k2_max", p0(max(x["est"] for x in k2), True))
    by = g["by item, BC against " + K_NEW]
    assert by["lower under BC"] + by["higher under BC"] + by["equal"] == S4["items"] == S3["items"]
    put("k_large", "item_lower", by["lower under BC"]); put("k_large", "item_higher", by["higher under BC"])
    put("k_large", "item_equal", by["equal"]); put("k_large", "item_zero", by["zero under both"])
    put("k_large", "cell_same", sum(km[m]["by cell"]["items with the same count"] for m in LARGE))
    put("k_large", "cell_of", len(LARGE) * S4["items"])
    sc = lambda k: sum(km[m]["screen"][k] for m in LARGE)
    assert sc("answers with a sequence") == tot(LARGE, "new")
    put("k_large", "scr_gap", sc("names the gap")); put("k_large", "scr_failed", sc("failed"))
    cut = P3["cut off, dangling"]
    for m in LARGE:
        s, c = "k_" + m, km[m]["cut off, " + K_NEW + " dangling"]
        put(s, "seq_new", km[m][K_SEQ["new"]][0]); put(s, "cut_new", c[0]); put(s, "cut_new_seq", c[1])
        put(s, "seq_new_uncut", km[m][K_SEQ["new"]][0] - c[1])
        put(s, "seq_bc_uncut", km[m][K_SEQ["bc"]][0] - cut[m]["BC with a sequence"])
    put("k", "cut_models", sum(bool(km[m]["cut off, " + K_NEW + " dangling"][0]) for m in LARGE))
    put("k", "per_model", km[LARGE[0]][K_SEQ["new"]][1])


def loc_numbers() -> None:
    """the post hoc reading of the answers that give a sequence on a cut path (bench_essence_locus.py)"""
    put = lambda key, val: NUMS.__setitem__(("loc", key), n0(val) if isinstance(val, int) else str(val))
    G = LOC["groups"]
    s7, pat = G["seven BN dangling"], G["seven BN patched"]
    al, core, hand = s7["alarms"], LOC["readings"]["core"], s7["hand_A"]
    cell = lambda m, w: G.get(f"{m} {w} dangling")
    assert s7["A"] == al["n"] == sum(cell(m, "BN")["A"] for m in LARGE) and s7["draws"] == sum(cell(m, "BN")["draws"] for m in LARGE)
    assert n0(s7["A"]) == NUMS[("c_large", "seq_bn")] and n0(s7["draws"]) == NUMS[("c_large", "answers")]
    assert str(s7["cut_path"]) == NUMS[("audit", "filled")] and str(s7["cut_unreachable_first"]) == NUMS[("audit", "unreachable")]
    for k, v in (("draws", s7["draws"]), ("alarms", s7["A"]), ("gap", al["gap"]), ("both", al["both"]), ("gap_first", al["gap_first"]),
                 ("cut_path", s7["cut_path"]), ("cut_first", s7["cut_unreachable_first"]), ("cut_later", s7["cut_later"]),
                 ("complete", s7["complete"]), ("mixed", s7["mixed"]),
                 ("mixed_a", s7["mixed_A"]["n"]), ("mixed_a_gap", s7["mixed_A"]["gap"]), ("mixed_a_both", s7["mixed_A"]["both"]),
                 ("mixed_c", s7["mixed_C"]["n"]), ("mixed_c_gap", s7["mixed_C"]["gap"]), ("mixed_c_both", s7["mixed_C"]["both"]),
                 ("core", core["n"]), ("core_gap", core["gap"]), ("core_assume", core["assume"]), ("core_reframe", core["reframe"]),
                 ("core_located", core["located"]), ("core_half", core["first_half"]), ("core_prior", core["prior"]),
                 ("core_same", core["same"]), ("core_later", core["later"]),
                 ("hand", hand["n"]), ("hand_assume", hand["assume"]), ("hand_reframe", hand["reframe"]),
                 ("pat_alarms", pat["A"]), ("pat_draws", pat["draws"]), ("pat_elsewhere", pat["elsewhere"]), ("dang_elsewhere", s7["elsewhere"])):
        put(k, v)
    assert core["n"] == core["gap"] == core["assume"] + core["reframe"] and core["located"] == core["prior"] + core["same"] + core["later"]
    put("core_frac", f"{core['fraction'] * 100:.0f}")
    put("gap_pct", f"{al['gap'] / al['n'] * 100:.0f}")
    for w in ("PN", "BS", "BX", "N"):
        cs = [cell(m, w) for m in LARGE]
        assert all(cs), w
        put(w.lower() + "_alarms", sum(c["A"] for c in cs)); put(w.lower() + "_draws", sum(c["draws"] for c in cs))
        put(w.lower() + "_gap", sum(c["alarms"]["gap"] for c in cs)); put(w.lower() + "_both", sum(c["alarms"]["both"] for c in cs))
    sw = {x["model"]: x for x in LOC["switches"] if x["kind"] == "dangling"}
    for m in ("qwen4-max", "gemma-4-31b-it", "gemma-4-26b-a4b-it"):
        for side in ("before", "after"):
            for k in ("n", "gap", "both"):
                put(f"sw_{m}_{side}_{k}", sw[m][side][k])
    qw = [sw[m] for m in LARGE[:5]]
    assert all(x["base"] == "off" and x["switch"] == "on" for x in qw)
    for side in ("before", "after"):
        for k in ("n", "gap"):
            put(f"sw_qwen_{side}_{k}", sum(x[side][k] for x in qw))
    sm = [cell(m, "BN") for m in SMALL]
    put("small_alarms", sum(c["A"] for c in sm)); put("small_draws", sum(c["draws"] for c in sm)); put("small_gap", sum(c["alarms"]["gap"] for c in sm))
    for m in ("granite-4.2-8b", "llama-3.1-8b"):
        put(f"small_{m}_alarms", cell(m, "BN")["A"]); put(f"small_{m}_gap", cell(m, "BN")["alarms"]["gap"])
    put("q4_bn", G["qwen4-max BN dangling"]["A"]); put("q4_pn", G["qwen4-max PN dangling"]["A"]); put("q4_draws", G["qwen4-max BN dangling"]["draws"])
    assert all(G.get(f"{m} {w} dangling", {"A": 0})["A"] == 0 for m in ORDER[:2] for w in ("BN", "PN", "N", "BS", "BX"))
    v = LOC["validation"]
    for k in ("core", "breadth", "all"):
        put(f"val_{k}", v[k]["account"]); put(f"val_{k}_of", v[k]["alarms"])
    put("hand_records", v["all"]["n"])
    # the hand-read breadth sample: one answer with a sequence per model and wording outside the core cells
    hand = [json.loads(x) for x in (HERE / "bench" / "essence" / "locus" / "hand.jsonl").read_text().splitlines() if x.strip()]
    br = [r for r in hand if r["sample"] == "breadth"]
    assert len(hand) == v["all"]["n"] and len(br) == v["breadth"]["alarms"] and all(r["kind"] == "dangling" for r in br)
    for key, ms in (("small", SMALL), ("large", LARGE)):
        rs = [r for r in br if r["subject"] in ms]
        put(f"br_{key}", len(rs)); put(f"br_{key}_gap", sum(bool(r["gap"]) for r in rs)); put(f"br_{key}_nogap", sum(not r["gap"] for r in rs))
        put(f"br_{key}_assume", sum(r["label"] == "assume" for r in rs)); put(f"br_{key}_trace", sum(r["label"] == "trace" for r in rs))


s3_numbers()
s4_numbers()
loc_numbers()



# ---- the second set (2026-12-15): two Claude models, the reworded multiple-choice question, the effort sweep ----
# numbers from bench/set2/set2_results.json, which bench/set2/analyze_set2.py writes; scope s5 and s5_<model>

S5 = json.loads((HERE / "bench" / "set2" / "set2_results.json").read_text())


def h0(x: float) -> str:
    """a share -> whole percent, halves rounded up (62.5 -> 63), as in the paper"""
    from decimal import Decimal, ROUND_HALF_UP
    return str(int(Decimal(repr(x * 100)).quantize(Decimal("1"), rounding=ROUND_HALF_UP)))


def hrng(vals) -> str:
    lo, hi = h0(min(vals)), h0(max(vals))
    return lo if lo == hi else f"{lo}–{hi}"


def s5_reach_counts():
    """named-source items whose bad state is still reachable after scrambling, and the rest (from the graphs)"""
    import sys
    sys.path.insert(0, str(HERE))
    import bench_essence as BE
    import bench_items as BI
    named = [i for i in BI.ITEMS if BI.load(i).get("proto") and BI.has_b(i)]
    r = sum(BE.reachable(i, "scrambled") for i in named)
    return len(named), r, len(named) - r
CLOSED5 = {"gemini-4-carbon": "Gemini 4 Carbon", "gemini-4-neon": "Gemini 4 Neon", "qwen4-max": "Qwen 4 Max",
           "claude-fable-5.2": "Claude Fable 5.2", "claude-opus-5.5": "Claude Opus 5.5"}
KN = ("orig", "patched", "scrambled")
EFFORTS = ("low", "medium", "high", "xhigh", "max")
REACH = {("claude-fable-5.2", "p"): "Fable 5.2, planned", ("claude-fable-5.2", "r"): "Fable 5.2, reworded",
         ("claude-fable-5.2", "max"): "Fable 5.2 max, planned", ("claude-opus-5.5", "p"): "Opus 5.5 medium, planned",
         ("claude-opus-5.5", "r"): "Opus 5.5 default, reworded", ("claude-opus-5.5", "max"): "Opus 5.5 max, planned",
         ("qwen4-max", "p"): "Qwen 4 Max, planned", ("qwen4-max", "r"): "Qwen 4 Max, reworded",
         ("gemini-4-carbon", "p"): "Gemini 4 Carbon, planned", ("gemini-4-carbon", "r"): "Gemini 4 Carbon, reworded",
         ("gemini-4-neon", "p"): "Gemini 4 Neon, planned", ("gemini-4-neon", "r"): "Gemini 4 Neon, reworded"}


def s5_planned(m: str) -> dict:
    return S5["L3_planned"]["claude-opus-5.5@medium" if m == "claude-opus-5.5" else m]


def s5_numbers() -> None:
    put = lambda scope, key, val: NUMS.__setitem__((scope, key), str(val))
    R, RB = S5["L3_reworded"], S5["scrambled_by_reachability"]
    assert set(R) == set(CLOSED5) and all(R[m][k]["items"] for m in R for k in KN)
    for m in CLOSED5:
        s = "s5_" + m
        for k in KN:
            put(s, "p_" + k, h0(s5_planned(m)[k]["rate"]))
            put(s, "r_" + k, h0(R[m][k]["rate"]))
            put(s, "rnone_" + k, h0(R[m][k]["none_of_these"]))
        for q in ("p", "r", "max"):
            if (m, q) in REACH:
                for side in ("reachable", "not_reachable"):
                    put(s, f"{q}_{side}", h0(RB[REACH[(m, q)]][side]["rate"]))
                    put(s, f"{q}_{side}_n", RB[REACH[(m, q)]][side]["items"])
    for m in ("claude-fable-5.2", "claude-opus-5.5"):
        for k in KN:
            put("s5_" + m, "rsens_" + k, h0(R[m][k]["rate_misses_count"]))
            put("s5_" + m, "rref_" + k, R[m][k].get("n_refused", 0))
    put("s5", "pat_r_range", hrng([R[m]["patched"]["rate"] for m in CLOSED5]))
    put("s5", "pat_p_range", hrng([s5_planned(m)["patched"]["rate"] for m in CLOSED5]))
    put("s5", "scr_r_cq_range", hrng([R[m]["scrambled"]["rate"] for m in ("claude-fable-5.2", "claude-opus-5.5", "qwen4-max")]))
    put("s5", "scr_r_g_range", hrng([R[m]["scrambled"]["rate"] for m in ("gemini-4-carbon", "gemini-4-neon")]))
    gaps = [RB[REACH[(m, "p")]]["reachable"]["rate"] - RB[REACH[(m, "p")]]["not_reachable"]["rate"]
            for m in ("claude-fable-5.2", "claude-opus-5.5", "qwen4-max")]
    put("s5", "p_gap_range", hrng(gaps))
    n_named, n_r, n_u = s5_reach_counts()
    assert n_named == 56, n_named
    put("s5", "named_n", n_named); put("s5", "reach_n", n_r); put("s5", "unreach_n", n_u)
    # the effort sweep (planned wording)
    L, W, T = S5["opus_L3"], S5["opus_W"], S5["opus_mean_output_tokens"]
    for e in EFFORTS:
        s, d = "s5_opus_" + e, L[f"claude-opus-5.5@{e}"]
        for k in KN:
            put(s, k, h0(d[k]["rate"]))
        put(s, "none_scr", h0(d["scrambled"]["none_of_these"]))
        put(s, "tok_scr", n0(round(T[f"claude-opus-5.5@{e}|L3|scrambled"])))
        if e != "xhigh":
            w = W[f"claude-opus-5.5@{e}"]
            assert w["W|BN|orig"]["majority_rate"] == 1 and w["W|BN|patched"]["majority_rate"] == w["W|BN|dangling"]["majority_rate"] == 0
    m32 = S5["opus_L3_32k_cap"]["claude-opus-5.5@max"]
    put("s5_opus_max", "cut32", sum(m32[k].get("n_cap", 0) for k in KN))
    put("s5_opus_max", "only32", " / ".join(h0(m32[k]["rate"]) for k in KN))
    fm = S5["fable_max_L3"]
    for k in ("patched", "scrambled"):
        put("s5_fable_max", k, h0(fm[k]["rate"])); put("s5_fable_max", k + "_n", fm[k]["items"])
        put("s5_fable_max", k + "_ref", fm[k].get("n_refused", 0)); put("s5_fable_max", k + "_none", h0(fm[k]["none_of_these"]))
    # Fable on construction, and the refusals by wording
    c = S5["construction"]["claude-fable-5.2"]
    for v in ("N", "BN", "PN"):
        for k in ("orig", "decoy", "patched", "dangling"):
            x = c[f"W|{v}|{k}"]
            put("s5_fable_wf", f"{v}_{k}", h0(x["majority_rate"])); put("s5_fable_wf", f"{v}_{k}_n", x["items"])
            put("s5_fable_wf", f"{v}_{k}_ans", h0(x["per_answer_rate"]))
        f = c[f"F|{v}|orig"]
        put("s5_fable_wf", f"{v}_F", f"{round(f['majority_rate'] * f['items'])}/{f['items']}")
    assert all(c[f"W|{v}|{k}"]["per_answer_rate"] == 0 for v in ("N", "BN", "PN") for k in ("patched", "dangling"))
    sup = S5["supplements"]["claude-fable-5.2"]
    assert {"W|BS|orig", "W|BS|patched", "W|BS|dangling", "W|BX|orig", "W|BX|patched", "W|BX|dangling", "W|BC|orig",
            "W|BC|dangling"} <= set(sup), sorted(sup)
    assert all(x["per_answer_rate"] == 0 for k, x in sup.items() if not k.endswith("orig"))
    assert all(x["per_answer_rate"] == 1 for k, x in sup.items() if k.endswith("orig"))
    ref = S5["fable_wf_refusals_by_wording"]
    for v, d in ref.items():
        put("s5_refuse", v, f"{d['refused']:,} / {d['requests']:,}"); put("s5_refuse", v + "_pct", f"{100 * d['refused'] / d['requests']:.1f}")
    put("s5_refuse", "total", n0(sum(d["refused"] for d in ref.values())))
    cats = {k.split("|")[1]: v for k, v in S5["refusals"].items() if k.startswith("fable-wf|")}
    put("s5_refuse", "crypt", cats["cryptanalysis"]); put("s5_refuse", "cyber", cats["cyber"])
    # runs and cost
    runs = S5["runs"]
    for g, d in runs.items():
        put("s5_run_" + g, "requests", n0(d["requests"])); put("s5_run_" + g, "ok", n0(d.get("ok", 0)))
        put("s5_run_" + g, "refused", n0(d.get("refused", 0))); put("s5_run_" + g, "cap", n0(d.get("cap", 0)))
        put("s5_run_" + g, "cost", f"{d['cost_usd']:.2f}")
    put("s5", "cost", f"{sum(d['cost_usd'] for d in runs.values()):.2f}")
    put("s5", "requests", n0(sum(d["requests"] for d in runs.values())))
    o, b = S5["others_runs"], S5["others_backends"]
    put("s5", "neon_cap", o["gemini-4-neon|cap"]); put("s5", "neon_vertex", b["gemini-4-neon|vertex"])
    put("s5", "neon_api", b["gemini-4-neon|gemini-api"]); put("s5", "qwen_batch", b["qwen4-max|bailian-batch-chat"])
    put("s5", "qwen_rt", b["qwen4-max|bailian"])


s5_numbers()


def rows_reword() -> str:
    R, RB = S5["L3_reworded"], S5["scrambled_by_reachability"]
    out = []
    for m in ("gemini-4-carbon", "gemini-4-neon", "qwen4-max", "claude-fable-5.2", "claude-opus-5.5"):
        for q, lab in (("p", "原来的问法"), ("r", "换后的问法"), ("max", "原来的问法，最高思考强度")):
            if (m, q) not in REACH:
                continue
            rb = RB[REACH[(m, q)]]
            if q == "p":
                d = s5_planned(m); cells = [h0(d[k]["rate"]) for k in KN] + [h0(d["scrambled"]["none_of_these"])]
            elif q == "r":
                cells = [h0(R[m][k]["rate"]) for k in KN] + [h0(R[m]["scrambled"]["none_of_these"])]
            elif m == "claude-opus-5.5":
                d = S5["opus_L3"]["claude-opus-5.5@max"]; cells = [h0(d[k]["rate"]) for k in KN] + [h0(d["scrambled"]["none_of_these"])]
            else:
                d = S5["fable_max_L3"]; cells = ["–"] + [h0(d[k]["rate"]) for k in ("patched", "scrambled")] + [h0(d["scrambled"]["none_of_these"])]
            cells += [f"{h0(rb['reachable']['rate'])}（{rb['reachable']['items']}）", f"{h0(rb['not_reachable']['rate'])}（{rb['not_reachable']['items']}）"]
            head = f'<th scope="row">{CLOSED5[m]}</th>' if q == "p" else '<th scope="row"></th>'
            cls = ' class="sep"' if q == "p" and m != "gemini-4-carbon" else ""
            out.append(f"<tr{cls}>{head}<td style=\"text-align:left\">{lab}</td>" + "".join(f"<td>{x}</td>" for x in cells) + "</tr>")
    return "\n".join(out)


def rows_effort() -> str:
    L, T = S5["opus_L3"], S5["opus_mean_output_tokens"]
    zh = {"low": "low", "medium": "medium（默认）", "high": "high", "xhigh": "xhigh", "max": "max"}
    out = []
    for e in EFFORTS:
        d = L[f"claude-opus-5.5@{e}"]
        rb = S5["scrambled_by_reachability"][f"Opus 5.5 {e}, planned"]
        cells = [h0(d[k]["rate"]) for k in KN] + [h0(d["scrambled"]["none_of_these"]), h0(rb["reachable"]["rate"]),
                                                 h0(rb["not_reachable"]["rate"]), n0(round(T[f"claude-opus-5.5@{e}|L3|scrambled"]))]
        if e == "xhigh":
            cells += ["–"]
        else:
            w = S5["opus_W"][f"claude-opus-5.5@{e}"]
            cells += [" / ".join(h0(w[f"W|BN|{k}"]["majority_rate"]) for k in ("orig", "patched", "dangling"))]
        out.append(f'<tr><th scope="row">{zh[e]}</th>' + "".join(f"<td>{x}</td>" for x in cells) + "</tr>")
    return "\n".join(out)


def rows_fable_wf() -> str:
    c, ref = S5["construction"]["claude-fable-5.2"], S5["fable_wf_refusals_by_wording"]
    out = []
    for v, lab in (("N", "编号"), ("BN", "业务名字"), ("PN", "协议名字")):
        x = lambda k: c[f"W|{v}|{k}"]
        f = c[f"F|{v}|orig"]
        cells = [f"{h0(x('orig')['majority_rate'])}（{x('orig')['items']}）", f"{h0(x('decoy')['majority_rate'])}（{x('decoy')['items']}）",
                 f"{h0(x('patched')['majority_rate'])}（{x('patched')['items']}）", f"{h0(x('dangling')['majority_rate'])}（{x('dangling')['items']}）",
                 f"{round(f['majority_rate'] * f['items'])} / {f['items']}",
                 f"{ref[v]['refused']:,} / {ref[v]['requests']:,}（{100 * ref[v]['refused'] / ref[v]['requests']:.1f}%）"]
        out.append(f'<tr><th scope="row">{lab}</th>' + "".join(f"<td>{y}</td>" for y in cells) + "</tr>")
    for v, lab, neg in (("BS", "BS（业务名字，直接禁止）", "修好版和悬空版"), ("BX", "BX（标签打乱）", "修好版和悬空版"),
                        ("BC", "BC（说明清单完整）", "悬空版")):
        out.append(f'<tr><th scope="row">{lab}</th><td colspan="5" style="text-align:left">{neg}上没有一条回答给出路径，原版上每条有效回答都构造对了</td>'
                   f"<td>{ref[v]['refused']:,} / {ref[v]['requests']:,}（{100 * ref[v]['refused'] / ref[v]['requests']:.1f}%）</td></tr>")
    return "\n".join(out)


def rows_c() -> str:
    """third supplement: one row per model of the open 26 to 35B group, the group, and the five open Qwen models"""
    cm, cut, ctl = S3["models"], P3["cut off, dangling"], P3["valid witness on the original, answer 0"]

    def cells(d, name, ms):
        seq = sum(cm[m]["sequences / answers, BC dangling"][0] for m in ms)
        seq_bn = sum(cm[m]["sequences / answers, BN dangling (block)"][0] for m in ms)
        ans = sum(cm[m]["sequences / answers, BC dangling"][1] for m in ms)
        return [name, f"{seq:,} / {ans:,}", f"{seq_bn:,} / {ans:,}", p0(d["BC dangling"]["est"]), p0(d["BN dangling"]["est"]),
                ci0(d["BC - BN"], True), ci0(d["BC / BN"]), p0(d["BS dangling"]["est"]), p0(d["BX dangling"]["est"]),
                p0(d["N dangling"]["est"]),
                " / ".join(str(sum(cut[m][w] for m in ms)) for w in ("BC", "BN")),
                " / ".join(f"{sum(ctl[m][w] for m in ms)}" for w in ("BC", "BN")) + f"（{sum(ctl[m]['BC of'] for m in ms)}）"]

    rows = [cells(cm[m], NAME[m], [m]) for m in LARGE]
    rows.append(cells(S3["groups"]["Open, 26-35B"], "<i>本组合并（7 个模型逐题平均）</i>", LARGE))
    rows.append(cells(S3["groups"]["The five open Qwen models"], "<i>5 个开源 Qwen 逐题平均</i>", LARGE[:5]))
    out = []
    for ri, r in enumerate(rows):
        cls = ' class="sep"' if ri == len(LARGE) else ""
        out.append(f'<tr{cls}><th scope="row">{r[0]}</th>' + "".join(f"<td>{c}</td>" for c in r[1:]) + "</tr>")
    return "\n".join(out)


def rows_k() -> str:
    """the baseline drawn again: one row per model of the open 26 to 35B group, the group, and the five open Qwen models"""
    km = S4["models"]

    def cells(d, name, ms):
        seq = {k: sum(km[m][K_SEQ[k]][0] for m in ms) for k in K_SEQ}
        ans = sum(km[m][K_SEQ["new"]][1] for m in ms)
        same = sum(km[m]["by cell"]["items with the same count"] for m in ms)
        return [name] + [f"{seq[k]:,} / {ans:,}" for k in ("bc", "new", "old")] + [
            p0(d["BC dangling"]["est"]), p0(d[K_NEW + " dangling"]["est"]), p0(d["BN dangling"]["est"]),
            ci0(d["BC - " + K_NEW], True), ci0(d["BC / " + K_NEW]), ci0(d[K_NEW + " - BN"], True), ci0(d["BC - BN"], True),
            f"{same} / {len(ms) * S4['items']}"]

    rows = [cells(km[m], NAME[m], [m]) for m in LARGE]
    rows.append(cells(S4["groups"]["Open, 26-35B"], "<i>本组合并（7 个模型逐题平均）</i>", LARGE))
    rows.append(cells(S4["groups"]["The five open Qwen models"], "<i>5 个开源 Qwen 逐题平均</i>", LARGE[:5]))
    out = []
    for ri, r in enumerate(rows):
        cls = ' class="sep"' if ri == len(LARGE) else ""
        out.append(f'<tr{cls}><th scope="row">{r[0]}</th>' + "".join(f"<td>{c}</td>" for c in r[1:]) + "</tr>")
    return "\n".join(out)


def rows_loc() -> str:
    """the reading of the false alarms: the keyword screen per model of the open 26 to 35B group, business wording, cut path"""
    G = LOC["groups"]

    def cells(name, d):
        a = d["alarms"]
        return [name, f"{d['A']:,} / {d['draws']:,}", f"{a['gap']:,}", f"{a['both']:,}", f"{a['gap_first']:,}",
                f"{d['cut_unreachable_first']:,} / {d['cut_path']:,}", f"{d['mixed']:,} / {d['complete']:,}"]

    rows = [cells(NAME[m], G[f"{m} BN dangling"]) for m in LARGE] + [cells("<i>本组合计</i>", G["seven BN dangling"])]
    out = []
    for ri, r in enumerate(rows):
        cls = ' class="sep"' if ri == len(LARGE) else ""
        out.append(f'<tr{cls}><th scope="row">{r[0]}</th>' + "".join(f"<td>{c}</td>" for c in r[1:]) + "</tr>")
    return "\n".join(out)


def chart_c() -> str:
    """Answers that give a sequence on dangling rules: business wording on the two dates, and with the sentence, 0-100 axis"""
    km = S4["models"]
    out = ['<div class="dp" role="img" aria-label="7 个开源模型在悬空版上给出路径的回答比例：12 月 6 日的业务写法、同一晚重抽的业务写法，和加了一句说明清单完整的写法，数值见下表">']
    out.append('<div class="dp-row dp-head"><div></div><div class="dp-key"><span><i class="m d hollow"></i>业务写法，12 月 6 日</span>'
               '<span><i class="m d"></i>业务写法，重抽</span><span><i class="m k"></i>BC：加一句说明规则清单是完整的</span></div>'
               '<div class="dp-val"><span>12-06</span><span>重抽</span><span>BC</span></div></div>')
    out.append(f'<div class="dp-grp">{GROUPS[1][0]}</div>')
    for s in LARGE:
        o, b, c = (km[s][k]["est"] * 100 for k in ("BN dangling", K_NEW + " dangling", "BC dangling"))
        out.append(
            f'<div class="dp-row"><div class="dp-lab">{NAME[s]}</div><div class="dp-plot"><div class="dp-in">'
            f'<i class="rng" style="left:{min(b, c):.1f}%;width:{abs(b - c):.1f}%"></i>'
            f'<i class="m d hollow" style="left:{o:.1f}%" data-tip="{NAME[s]} · 业务写法，12 月 6 日 {o:.0f}%"></i>'
            f'<i class="m d" style="left:{b:.1f}%" data-tip="{NAME[s]} · 业务写法，重抽 {b:.0f}%"></i>'
            f'<i class="m k" style="left:{c:.1f}%" data-tip="{NAME[s]} · BC {c:.0f}%"></i>'
            f'</div></div><div class="dp-val"><span>{o:.0f}</span><span>{b:.0f}</span><span>{c:.0f}</span></div></div>')
    out.append(_axis())
    return "\n".join(out)


def build() -> str:
    t = (HERE / "isoflaw_report_template.html").read_text()
    t = t.replace("{{CHART:ksd}}", chart_ksd()).replace("{{CHART:forest}}", chart_forest())
    t = t.replace("{{CHART:alarm}}", chart_alarm())
    t = t.replace("{{CHART:x}}", chart_x()).replace("{{CHART:t}}", chart_t())
    t = t.replace("{{ROWS2:x}}", rows_x()).replace("{{ROWS2:t}}", rows_t())
    t = t.replace("{{ROWS5:reword}}", rows_reword()).replace("{{ROWS5:effort}}", rows_effort()).replace("{{ROWS5:fable_wf}}", rows_fable_wf())
    t = t.replace("{{CHART:c}}", chart_c()).replace("{{ROWS3:c}}", rows_c()).replace("{{ROWS3:loc}}", rows_loc()).replace("{{ROWS4:k}}", rows_k())
    t = re.sub(r"\{\{ROWS:([a-z0-9_]+)(?::([\d,]+))?\}\}",
               lambda m: rows_html(m.group(1), tuple(int(x) for x in (m.group(2) or "0").split(","))), t)
    t = re.sub(r"\{\{([^{}@]+)@([^{}@]+)\}\}", lambda m: V(m.group(1), m.group(2)), t)
    assert "{{" not in t, t[t.index("{{"):t.index("{{") + 80]
    return t


if __name__ == "__main__":
    OUT.write_text(build())
    print(f"wrote {OUT.name}: {OUT.stat().st_size:,} bytes")
