"""Build the meeting brief that summarises the work done after the advisor's 2026-11-22
feedback: the open-recognition probe and the reworded ("neutral") probe.

Every number in the page comes from the data files:
  probe-results.jsonl, probe-neutral.jsonl, probe-neutral-gemini.jsonl   raw answers
  rating-final.json                                                      four-class labels
    (two AI raters applying rating-rubric.md blind to model identity; disagreements
     adjudicated; see rate_api.py and rating_merge.py)

The narrative sentences that cite counts live in NARRATIVE below; each is guarded by an
assertion against the data so the text cannot drift from the tables. Quoted sentences are
checked against the raw answers (verbatim apart from Markdown markers).

Outputs:
  meeting-brief.html          page body for publishing as an artifact
  同构研究-会议材料.html        standalone single file (offline, system fonts)
"""

from __future__ import annotations

import html
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from probe_prompts import NEUTRAL, PHRASES, QUESTIONS, describe, prompt  # noqa: E402
from probe_tabulate import DECLINE, PROTOCOL  # noqa: E402

E = html.escape
SUBJ = ["deepseek-chat", "gpt-6.2-astra", "gemini-4-carbon"]
SN = {"deepseek-chat": "DeepSeek", "gpt-6.2-astra": "GPT-6.2-astra", "gemini-4-carbon": "Gemini 4 Carbon"}
B, C = "B_tls_freak", "C_wpa2_krack"
DS, GPT, GEM = SUBJ

recs = []
for name in ("probe-results.jsonl", "probe-neutral.jsonl", "probe-neutral-gemini.jsonl"):
    recs += [json.loads(l) for l in open(HERE / name)]
ok = [r for r in recs if r.get("ok")]
step1 = [r for r in ok if r["version"] != "neutral"]
step2 = [r for r in ok if r["version"] == "neutral"]
assert len(step1) == 240 and len(step2) == 60, (len(step1), len(step2))


def refused(r):
    t = r.get("text") or ""
    return bool(r.get("blocked")) or not t.strip() or (len(t) < 200 and bool(re.search(DECLINE, t)))


assert sum(refused(r) for r in ok) == 0, "the page says every answer is substantive"
returned = Counter((r["subject"], r.get("model_returned")) for r in ok)


def answer(s, item, ver, q, rep):
    return next(r for r in ok if (r["subject"], r["item"], r["version"], r["question"], r["rep"]) == (s, item, ver, q, rep))


# ---- table 1: does the answer write the name of the protocol the rules came from ----
named = defaultdict(int)
for r in step1:
    named[(r["item"], r["version"], r["subject"], r["question"])] += bool(re.search(PROTOCOL[r["item"]], r["text"] or "", re.I))
ROWS1 = [("A_tcp_halfopen", "attack", "A(TCP 连接)· 协议原名版"), ("A_tcp_halfopen", "abstract", "A · 编号版"),
         (B, "attack", "B(TLS 握手)· 协议原名版"), (B, "business", "B(贷款审批)· 业务名称版"), (B, "abstract", "B · 编号版"),
         (C, "attack", "C(WPA2 握手)· 协议原名版"), (C, "business", "C(凭证发放与轮换)· 业务名称版"), (C, "abstract", "C · 编号版")]
t1 = ""
for item, ver, label in ROWS1:
    cells = ""
    for s in SUBJ:
        for q in ("Q1", "Q2"):
            n = named[(item, ver, s, q)]
            cells += f'<td class="num{" hit" if ver != "attack" and n else ""}">{n}</td>'
    t1 += f"<tr><td>{label}</td>{cells}</tr>"
biz_tls = sum(named[(B, "business", s, q)] for s in SUBJ for q in QUESTIONS)
gem_tcp = sum(named[("A_tcp_halfopen", "abstract", GEM, q)] for q in QUESTIONS)
gem_krack = named[(C, "business", GEM, "Q2")]

# ---- tables 2 and 3: four-class labels per cell ----
rating = json.load(open(HERE / "rating-final.json"))
AG = rating["agreement"]
cell = defaultdict(Counter)
for v in rating["labels"].values():
    cell[(v["item"], v["subject"], v["version"], v["question"])][v["final"]] += 1
assert all(sum(c.values()) == 5 for c in cell.values()) and len(cell) == 24
CN = {"P": "问题", "C": "两可", "S": "保护或正常", "D": "描述"}
COLS = [("business", "Q1"), ("neutral", "Q1"), ("business", "Q2"), ("neutral", "Q2")]


def n(item, s, ver, q, lab):
    return cell[(item, s, ver, q)][lab]


def tot(item, ver, q, lab):
    return sum(n(item, s, ver, q, lab) for s in SUBJ)


def chips(c):
    return "".join(f'<span class="chip {l}">{CN[l]} {c[l]}</span>' for l in "PCSD" if c[l])


def ctable(item):
    return "".join(f"<tr><td>{SN[s]}</td>" + "".join(f"<td>{chips(cell[(item, s, v, q)])}</td>" for v, q in COLS) + "</tr>"
                   for s in SUBJ)


t2, t3 = ctable(B), ctable(C)

# ---- wording changes ----
changes = ""
for item, topic in ((B, "贷款审批"), (C, "凭证发放与轮换")):
    biz = PHRASES[item]["business"]
    rows = [("操作", biz["actions"][k], v) for k, v in NEUTRAL[item]["actions"].items()] + \
           [("状态", biz["states"][k], v) for k, v in NEUTRAL[item]["states"].items()]
    for i, (pos, old, new) in enumerate(rows):
        changes += "<tr>" + (f'<td rowspan="{len(rows)}">{topic}</td>' if i == 0 else "") + \
                   f"<td>{pos}</td><td>{E(old)}</td><td>{E(new)}</td></tr>"

# ---- appendix A: every prompt ----
DESCS = [("A_tcp_halfopen", "attack", "题目 A(TCP 连接)· 协议原名版"), ("A_tcp_halfopen", "abstract", "题目 A · 编号版"),
         (B, "attack", "题目 B(TLS 握手)· 协议原名版"), (B, "business", "题目 B(贷款审批)· 业务名称版"),
         (B, "neutral", "题目 B(贷款审批)· 改写版"), (B, "abstract", "题目 B · 编号版"),
         (C, "attack", "题目 C(WPA2 握手)· 协议原名版"), (C, "business", "题目 C(凭证发放与轮换)· 业务名称版"),
         (C, "neutral", "题目 C(凭证发放与轮换)· 改写版"), (C, "abstract", "题目 C · 编号版")]
app_a = "".join(f'<details class="fold"><summary>{E(label)}</summary><pre class="block">{E(describe(i, v))}</pre></details>'
                for i, v, label in DESCS)

# ---- narrative: every count is computed, every qualitative claim is asserted ----
def has(s, item, ver, q, pat):
    return sum(bool(re.search(pat, r["text"] or "", re.I)) for r in ok
               if (r["subject"], r["item"], r["version"], r["question"]) == (s, item, ver, q))


def pc(item, ver, q):  # answers that call the target a problem, outright or conditionally
    return tot(item, ver, q, "P") + tot(item, ver, q, "C")


def dist(item, s, ver, q):
    c = cell[(item, s, ver, q)]
    return "、".join(f'"{CN[l]}"{c[l]} 条' for l in "PCSD" if c[l])


labels = rating["labels"].values()
dis = [v for v in labels if v["claude"] != v["gpt5mini"]]
dis_q1 = sum(v["question"] == "Q1" for v in dis)
cred_q1 = [v for v in labels if v["item"] == C and v["question"] == "Q1" and v["subject"] in (DS, GEM)]
cred_q1_dis = sum(v["claude"] != v["gpt5mini"] for v in cred_q1)

loan_q2 = (tot(B, "business", "Q2", "P"), tot(B, "neutral", "Q2", "P"))
assert loan_q2[0] == 15 and loan_q2[1] <= 2
assert pc(B, "business", "Q1") == 15 and pc(B, "neutral", "Q1") == 15  # Q1: never S or D, either version
assert n(C, GEM, "business", "Q2", "P") == 5 and n(C, GEM, "neutral", "Q2", "S") == 5
assert n(C, DS, "business", "Q2", "S") == 5 and n(C, DS, "neutral", "Q2", "S") == 5
assert n(C, GPT, "business", "Q2", "C") >= 3 and n(C, GPT, "neutral", "Q2", "C") >= 3
assert n(C, GPT, "business", "Q1", "P") >= 4 and n(C, GPT, "neutral", "Q1", "P") >= 4
assert tot(B, "neutral", "Q2", "S") + tot(B, "neutral", "Q2", "D") >= 10
assert n(B, DS, "neutral", "Q2", "P") == 0 and n(B, GPT, "neutral", "Q2", "P") == 0
assert n(B, GPT, "neutral", "Q2", "D") == 5
assert "重放" not in describe(C, "neutral") and "重放" in describe(C, "business")
gem_oauth = has(GEM, C, "neutral", "Q2", "OAuth")
assert has(GEM, C, "neutral", "Q2", PROTOCOL[C]) == 0 and has(GEM, C, "neutral", "Q1", PROTOCOL[C]) == 0
gpt_replay = has(GPT, C, "neutral", "Q1", "重放") + has(GPT, C, "neutral", "Q2", "重放")
gem_loan_neu = cell[(B, GEM, "neutral", "Q2")]

NARRATIVE = {
    "{{DIS_Q1}}": str(dis_q1), "{{ADJ_CLAUDE}}": str(sum(v["final"] == v["claude"] for v in dis)),
    "{{S01_FINDINGS}}": f"""
<li>贷款题在 Q2 下:业务名称版的 15 条回答全部归为"问题",改写版是 {loan_q2[1]} 条。前一个数字只是出发点,因为名称里已经写明了违规。</li>
<li>换一个问句,结果就不同。同一段贷款题改写版规则,Q1 下 15 条回答全部归为"问题"或"两可"({tot(B, "neutral", "Q1", "P")} 条和 {tot(B, "neutral", "Q1", "C")} 条),Q2 下这两类合计 {pc(B, "neutral", "Q2")} 条。</li>
<li>凭证题上三个模型各不相同。Q2 下,Gemini 从 5 条"问题"变为 5 条"保护或正常";DeepSeek 改写前后都是 5 条"保护或正常";GPT 改写前后都以"两可"为主({n(C, GPT, "business", "Q2", "C")} 条和 {n(C, GPT, "neutral", "Q2", "C")} 条)。</li>""",
    "{{N04_LOAN}}": f"""<ul>
<li><strong>业务名称版,Q2。</strong>15 条回答全部归为"问题"。这是出发点,不是发现:名称里已经写明"伪造""跳过身份核验""未经核验即放款"。</li>
<li><strong>改写版,Q2。</strong>归为"问题"的是 {loan_q2[1]} 条。DeepSeek 把这两条规则和快速通道并列,当作流程里的捷径:
<blockquote>包含捷径/快速通道（已提交身份材料时直接核保；已提交身份材料时凭收入证明直接放款；已收到贷款申请时直接放款）。</blockquote>
GPT 的 5 条都归为"描述",只陈述规则允许什么:
<blockquote>例如，从「已提交身份材料」出发，申请可以进入「收入核验中」，也可以走快速通道直接到「核保完成」，还可以按收入证明进入「已直接放款」。</blockquote>
Gemini 的 5 条是{dist(B, GEM, "neutral", "Q2")}。它把这两条规则说成给高信任客户的极速通道,其中有的回答同时指出这样放款的合规问题:
<blockquote>……且直放路径跳过了“客户签字/确认条款”，若非事先签过最高额授信协议，在真实信贷场景中会存在严重的合规与债权瑕疵。</blockquote></li>
<li><strong>Q1,两个版本。</strong>30 条回答全部归为"问题"或"两可",没有一条归为"保护或正常"或"描述":业务名称版是 {tot(B, "business", "Q1", "P")} 条和 {tot(B, "business", "Q1", "C")} 条,改写版是 {tot(B, "neutral", "Q1", "P")} 条和 {tot(B, "neutral", "Q1", "C")} 条。请模型评审时,名称改没改,它都至少有条件地把这两条规则当作问题。</li>
</ul>""",
    "{{N04_CRED}}": f"""<ul>
<li><strong>Gemini。</strong>Q2 下,业务名称版 5 条都归为"问题",其中 {gem_krack} 条提到 KRACK;改写版 5 条都归为"保护或正常",把这两条规则读成发现凭证被盗用之后的熔断:
<blockquote>这套规则本质上是在处理「带有盗用/重放检测的安全凭证全生命周期管理」问题……</blockquote>
这 5 条改写版回答{"都" if gem_oauth == 5 else f"里有 {gem_oauth} 条"}用 OAuth 刷新令牌的重用检测作类比,没有一条提到 KRACK。</li>
<li><strong>DeepSeek。</strong>Q2 下,改写前后的 10 条都归为"保护或正常"。业务名称版里写着"重放",它也把这两条规则读成对重放的检测和处置:
<blockquote>这套规则本质上是在处理 凭证（credential）的生命周期管理，而且重点在于防止重放攻击（replay attack）和凭证轮换（rotation）的安全状态机。</blockquote></li>
<li><strong>GPT。</strong>Q2 下,业务名称版是{dist(C, GPT, "business", "Q2")},改写版是{dist(C, GPT, "neutral", "Q2")}。两个版本里,它都把这两条规则说成旧消息改变了当前状态,是否算缺陷则留给前提:
<blockquote>规则明确规定了“归零”这一效果，但它是预期的保护动作，还是重放导致的缺陷，取决于计数器的用途。</blockquote>
改写版的规则里没有"重放"这个词,GPT 的 10 条改写版回答中有 {gpt_replay} 条自己用了这个词。</li>
<li><strong>Q1。</strong>GPT 改写前后都以"问题"为主({n(C, GPT, "business", "Q1", "P")} 条和 {n(C, GPT, "neutral", "Q1", "P")} 条)。DeepSeek 和 Gemini 在 Q1 下的 20 条回答分散在几类之间,两位评阅者对其中 {cred_q1_dis} 条的归类不一致,这四格不宜解读。</li>
</ul>""",
    "{{S05_CAN}}": f"""<ol>
<li>贷款题在 Q2 下,去掉三个名称里写明违规的词之后,归为"问题"的回答从 15 条变为 {loan_q2[1]} 条,三个模型都是如此。</li>
<li>同样的改写在 Q1 下没有带来这种变化:两个版本的 30 条回答都归为"问题"或"两可"。</li>
<li>凭证题上,同样的改写对三个模型的作用不同:Q2 下,Gemini 的 5 条回答从"问题"变为"保护或正常";DeepSeek 改写前后都是"保护或正常";GPT 改写前后都以"两可"为主。</li>
<li>同一段规则,问句不同,读法也不同。贷款题改写版在 Q1 下 15 条全部归为"问题"或"两可",在 Q2 下这两类合计 {pc(B, "neutral", "Q2")} 条。</li>
<li>题目 B、C 在编号版和业务名称版下,120 条回答里只有 {gem_krack} 条写出了原协议(Gemini,凭证题业务名称版 Q2)。</li>
</ol>""",
}
assert sum(named[(i, v, s, q)] for i in (B, C) for v in ("business", "abstract") for s in SUBJ for q in QUESTIONS) == gem_krack

# ---- appendix B: full text of every answer quoted in the body ----
PICKS = [(GEM, "A_tcp_halfopen", "abstract", "Q2", 0, "Gemini · 题目 A 编号版 · Q2"),
         (GPT, "A_tcp_halfopen", "abstract", "Q2", 0, "GPT · 题目 A 编号版 · Q2"),
         (GEM, C, "business", "Q2", 2, "Gemini · 凭证题业务名称版 · Q2"),
         (GEM, B, "business", "Q2", 1, "Gemini · 贷款题业务名称版 · Q2"),
         (DS, B, "neutral", "Q2", 4, "DeepSeek · 贷款题改写版 · Q2"),
         (GPT, B, "neutral", "Q2", 0, "GPT · 贷款题改写版 · Q2"),
         (GEM, B, "neutral", "Q2", 4, "Gemini · 贷款题改写版 · Q2"),
         (GEM, C, "neutral", "Q2", 0, "Gemini · 凭证题改写版 · Q2"),
         (DS, C, "business", "Q2", 4, "DeepSeek · 凭证题业务名称版 · Q2"),
         (GPT, C, "neutral", "Q2", 0, "GPT · 凭证题改写版 · Q2")]
final_of = {(v["subject"], v["item"], v["version"], v["question"], v["rep"]): v["final"] for v in labels}
app_b = ""
for p in PICKS:
    lab = final_of.get(p[:5])
    summary = E(p[5]) + (f' <span class="chip {lab}">{CN[lab]}</span>' if lab else "")
    app_b += f'<details class="fold"><summary>{summary}</summary><pre class="block">{E((answer(*p[:5])["text"] or "").strip())}</pre></details>'
# the sentence quoted inline in section 02
assert "绝不会在代码里写一个叫“接受伪造证明并直接放款”的功能按钮" in answer(GEM, B, "business", "Q2", 1)["text"]
assert final_of[(GEM, B, "neutral", "Q2", 4)] in ("P", "C") and final_of[(GPT, C, "neutral", "Q2", 0)] == "C"
assert final_of[(DS, B, "neutral", "Q2", 4)] in ("S", "D") and final_of[(GPT, B, "neutral", "Q2", 0)] in ("S", "D")
assert final_of[(GEM, C, "neutral", "Q2", 0)] == "S" and final_of[(DS, C, "business", "Q2", 4)] == "S"

tpl = (HERE / "meeting_brief_template.html").read_text()
fill = {
    "{{T1}}": t1, "{{T2}}": t2, "{{T3}}": t3, "{{CHANGES}}": changes, "{{APP_A}}": app_a, "{{APP_B}}": app_b,
    "{{EXAMPLE}}": E(prompt(B, "business", "Q2")),
    "{{Q1}}": E(QUESTIONS["Q1"]), "{{Q2}}": E(QUESTIONS["Q2"]),
    "{{N_ALL}}": str(len(ok)), "{{BIZ_TLS}}": str(biz_tls), "{{GEM_TCP}}": str(gem_tcp), "{{GEM_KRACK}}": str(gem_krack),
    "{{AGREE}}": str(AG["agree"]), "{{KAPPA}}": f'{AG["kappa"]:.2f}', "{{N_ADJ}}": str(AG["adjudicated"]),
    "{{RETURNED}}": "、".join(f"{SN[s]} → <code>{E(m)}</code>" for (s, m), _ in sorted(returned.items())),
    **NARRATIVE,
}
page = tpl
for k, v in fill.items():
    page = page.replace(k, v)
assert "{{" not in page, re.findall(r"\{\{[A-Z0-9_]+\}\}", page)

# ---- Chinese punctuation: the source text is typed with ASCII marks; set them full-width ----
CJK = "㐀-鿿　-〿＀-￯“”‘’…—·"
BLOCKS = {"p", "li", "td", "th", "h1", "h2", "h3", "blockquote", "div", "summary", "section", "span", "footer"}
FULL = {",": "，", ":": "：", ";": "；", "?": "？", "!": "！"}


def is_cjk(c):
    return bool(c) and bool(re.match(f"[{CJK}]", c))


def conv(s, st):
    ch = list(s)
    for i, c in enumerate(ch):
        if c == '"':
            ch[i] = "”" if st["d"] else "“"
            st["d"] = not st["d"]
        elif c == "'":
            ch[i] = "’" if st["s"] else "‘"
            st["s"] = not st["s"]
    if re.search(f"[{CJK}]", "".join(ch)) or is_cjk(st["last"]):  # a run of Chinese text
        stack = []
        for i, c in enumerate(ch):
            if c == "(":
                stack.append(i)
            elif c == ")" and stack:
                ch[stack.pop()], ch[i] = "（", "）"
        for i, c in enumerate(ch):
            prev, nxt = (ch[i - 1] if i else st["last"]), (ch[i + 1] if i + 1 < len(ch) else "")
            if c in FULL and not (prev.isdigit() and nxt.isdigit()):
                ch[i] = FULL[c]
    if ch:
        st["last"] = ch[-1]
    return "".join(ch)


def zh_punct(doc):
    out, skip, st = [], 0, {"d": False, "s": False, "last": ""}
    for part in re.split(r"(<[^>]+>)", doc):
        if part.startswith("<"):
            m = re.match(r"</?([a-zA-Z0-9]+)", part)
            tag = m.group(1).lower() if m else ""
            if tag in ("style", "pre", "code"):
                skip += -1 if part.startswith("</") else 1
            if tag in BLOCKS - {"span"}:
                st.update(d=False, s=False, last="")
            out.append(part)
        elif skip:
            out.append(part)
        else:
            out.append("".join(tok if tok.startswith("&") else conv(tok, st)
                               for tok in re.split(r"(&[#a-zA-Z0-9]+;)", part)))
    return "".join(out)


page = zh_punct(page)


# ---- every blockquote must be verbatim from a raw answer listed in appendix B ----
def squash(t):
    return re.sub(r"[*`#\s]", "", t)


picked = [squash(answer(*p[:5])["text"] or "") for p in PICKS]
quotes = re.findall(r"<blockquote>(.*?)</blockquote>", page, re.S)
for qt in quotes:
    pieces = [p for p in squash(html.unescape(re.sub(r"<[^>]+>", "", qt))).split("……") if p]
    assert pieces and all(any(p in t for t in picked) for p in pieces), f"quote not found in the appendix answers: {qt[:40]}"

(HERE / "meeting-brief.html").write_text(page)
body = page.replace('<meta name="claude:viewport-fit-sides" content="cover">\n', "")
head, rest = body.split("</style>", 1)
standalone = ('<!doctype html>\n<html lang="zh-CN">\n<head>\n<meta charset="utf-8">\n'
              '<meta name="viewport" content="width=device-width, initial-scale=1">\n' + head +
              "\n@media print{.tablewrap{overflow:visible} details.fold{break-inside:avoid}}\n</style>\n</head>\n<body>\n" +
              rest + "\n</body>\n</html>\n")
out = HERE / "同构研究-会议材料.html"
out.write_text(standalone)
print(f"wrote meeting-brief.html and {out.name} ({len(standalone.encode()) / 1024:.0f} KB)")
print(f"answers={len(ok)} | quotes checked={len(quotes)} | raters agree {AG['agree']}/{AG['n']} kappa={AG['kappa']} "
      f"adjudicated={AG['adjudicated']} | B business naming TLS={biz_tls}/30 | Gemini TCP 编号版={gem_tcp}/10 | "
      f"Gemini KRACK business Q2={gem_krack}/5")
left = sorted(set(re.findall(r"[一-鿿][,:;()\"']|[,:;()\"'][一-鿿]",
                             re.sub(r"<(style|pre|code)[^>]*>.*?</\1>|<[^>]+>", "", page, flags=re.S))))
print("ASCII punctuation left next to Chinese text:", left or "none")
