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


def build() -> str:
    t = (HERE / "isoflaw_report_template.html").read_text()
    t = t.replace("{{CHART:ksd}}", chart_ksd()).replace("{{CHART:forest}}", chart_forest())
    t = t.replace("{{CHART:alarm}}", chart_alarm())
    t = t.replace("{{CHART:x}}", chart_x()).replace("{{CHART:t}}", chart_t())
    t = t.replace("{{ROWS2:x}}", rows_x()).replace("{{ROWS2:t}}", rows_t())
    t = re.sub(r"\{\{ROWS:([a-z0-9_]+)(?::([\d,]+))?\}\}",
               lambda m: rows_html(m.group(1), tuple(int(x) for x in (m.group(2) or "0").split(","))), t)
    t = re.sub(r"\{\{([^{}@]+)@([^{}@]+)\}\}", lambda m: V(m.group(1), m.group(2)), t)
    assert "{{" not in t, t[t.index("{{"):t.index("{{") + 80]
    return t


if __name__ == "__main__":
    OUT.write_text(build())
    print(f"wrote {OUT.name}: {OUT.stat().st_size:,} bytes")
