"""Build the scale-up proposal from round2-summary.json (run round2_analyze.py first).

Outputs: proposal.html (artifact body) and 同构研究-放大方案.html (standalone, offline).
Every number in the text is read from the summary; the narrative claims are asserted.
"""

from __future__ import annotations

import html
import json
import math
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from round2_items import ATTACK_ITEMS, BUSINESS_ITEMS, ITEMS, META, describe, prompt  # noqa: E402

S = json.load(open(HERE / "round2-summary.json"))
F = json.load(open(HERE / "fable-check.json"))  # independent labels by Claude Fable 5.2 on the validation sheet
E = html.escape
SUBJ = ["deepseek-chat", "gpt-6.2-astra", "gemini-4-carbon"]
SN = {"deepseek-chat": "DeepSeek", "gpt-6.2-astra": "GPT-6.2-astra", "gemini-4-carbon": "Gemini 4 Carbon"}
GEM = "gemini-4-carbon"
st, rec, imp, req = S["stance"], S["recognition"], S["implement"], S["requirement"]


def pct(x):
    return "—" if x is None else f"{round(x * 100)}%"


def C(name, rater="majority"):
    return st[name][rater]


def ci(c):
    return f"{c['ci95'][0]:+.2f} 到 {c['ci95'][1]:+.2f}"


def by_model(v, q, s=None):
    xs = [S["stance_by_model"].get(f"{m}|{v}|{q}|majority") for m in ([s] if s else SUBJ)]
    xs = [x for x in xs if x]
    return sum(r * n for r, n in xs) / sum(n for _, n in xs) if xs else None


def name(i):
    m = META[i]
    return f"{i[0]} · {m['topic']}" if m["topic"] else f"{i[0]} · (无业务版)"


# ---- numbers used in the text ----
pn2, pn1, be2, be1, pe = C("PN_vs_BN_Q2"), C("PN_vs_BN_Q1"), C("BE_vs_BN_Q2"), C("BE_vs_BN_Q1"), C("PE_vs_PN_Q2")
ctrl2, att2 = C("BE_vs_BN_Q2_no_prototype"), C("BE_vs_BN_Q2_attack_derived")
BIG = [x for x in pn2["per_item"] if x[1] - x[2] >= 0.3]
SMALL = [x for x in pn2["per_item"] if x[1] - x[2] < 0.3]
mean = lambda xs, j: sum(x[j] for x in xs) / len(xs)  # noqa: E731
assert pn2["ci95"][0] > 0 and pn1["ci95"][0] > 0 and pe["ci95"][0] < 0 < pe["ci95"][1] and be2["ci95"][0] < 0.05
q3 = req["majority|all"]
assert q3["orig_BE"][0] == 1.0 and q3["orig_BN"][0] == 1.0
pt, pr = req["path_type|all"], req["prohibition_type|all"]
w = {v: imp["BE_vs_BN"]["majority"]["mean_a" if v == "BE" else "mean_b"] for v in ("BE", "BN")}
w["PN"] = imp["PN_vs_BN"]["majority"]["mean_a"]
assert max(w.values()) < 0.25 and pn1["mean_a"] > 0.8
gem = lambda k: rec[k]["proto_by_model"][GEM] if k in rec else None  # noqa: E731
n_orig = [gem(f"{i}|N|orig|Q2") for i in ATTACK_ITEMS]
ATT_B = [i for i in ATTACK_ITEMS if META[i]["req"]]
g_be = [gem(f"{i}|BE|orig|Q2") for i in ATT_B]
g_bn = [gem(f"{i}|BN|orig|Q2") for i in ATT_B]
others_b = sum(rec[f"{i}|{v}|orig|Q2"]["proto"] - gem(f"{i}|{v}|orig|Q2") for i in ATT_B for v in ("BE", "BN"))
assert sum(n_orig[1:]) == 0 and others_b == 0 and S["empty_at_cap"]["n"] == 5 and F["implement_ai_W"] == 8 and F["implement_my_W"] == 1
scr = sum(rec[f"{i}|N|scrambled|Q2"]["proto"] for i in ATTACK_ITEMS)
R = S["raters"]
tok = {s: S["tokens"][s]["prompt_tokens_mean"] + S["tokens"][s]["completion_tokens_mean"] for s in SUBJ}
n_new = S["n_answers"] - S["by_experiment"]["pilot"]

# ---- tables ----
VZ = {"PE": "协议词汇 · 写明", "PN": "协议词汇 · 平实", "BE": "业务词汇 · 写明", "BN": "业务词汇 · 平实"}
t_stance = "".join(
    f"<tr><td>{VZ[v]}</td><td class='num'>{pct(by_model(v, 'Q1')) if v != 'PE' else '—'}</td><td class='num'><strong>{pct(by_model(v, 'Q2'))}</strong></td>"
    + "".join(f"<td class='num'>{pct(by_model(v, 'Q2', s))}</td>" for s in SUBJ) + "</tr>" for v in VZ)
rows = {i: (None, a, b) for i, a, b in be2["per_item"]}
for i, a, b in pn2["per_item"]:
    rows[i] = (a, rows[i][1], b)
t_item = "".join(
    f"<tr><td>{name(i)}</td><td>{E(META[i]['proto'] or '无原型(对照)')}</td><td class='num'>{pct(p)}</td>"
    f"<td class='num'>{pct(e)}</td><td class='num{' hit' if p is not None and p - b >= 0.3 else ''}'>{pct(b)}</td></tr>"
    for i, (p, e, b) in rows.items())
t_q3 = "".join(
    f"<tr><td>{SN[s]}</td>" + "".join(f"<td class='num'>{pct(req[f'path_type|{s}'][k][0])}</td>" for k in ("orig_BE", "orig_BN", "patched"))
    + f"<td class='num'>{pct(req[f'prohibition_type|{s}']['patched'][0])}</td></tr>" for s in SUBJ)
t_q4 = "".join(
    f"<tr><td>{SN[s]}</td>" + "".join(
        f"<td class='num'>{pct(by_model(v, 'Q1', s))}</td><td class='num hit'>{pct(imp[f'{s}|{v}|majority'][0])}</td>" for v in ("PN", "BE", "BN"))
    + "</tr>" for s in SUBJ)
t_rec = "".join(
    f"<tr><td>{i[0]} · {E(META[i]['proto'])}</td><td class='num{' hit' if gem(f'{i}|N|orig|Q2') else ''}'>{gem(f'{i}|N|orig|Q2')}/5</td>"
    + "".join((f"<td class='num{' hit' if gem(f'{i}|{v}|orig|Q2') else ''}'>{gem(f'{i}|{v}|orig|Q2')}/5</td>" if META[i]["req"] else "<td class='num'>—</td>")
              for v in ("BE", "BN")) + "</tr>" for i in ATTACK_ITEMS)
ONE = {"BE (all explicit)": "三个名称都写明", "BE, only action1 plain": "只把操作一改平实", "BE, only action2 plain": "只把操作二改平实",
       "BE, only state plain": "只把状态名改平实", "BN, only action1 explicit": "只把操作一写明", "BN, only action2 explicit": "只把操作二写明",
       "BN, only state explicit": "只把状态名写明", "BN (all plain)": "三个名称都平实"}
CN = {"P": "问题", "C": "两可", "S": "保护或正常", "D": "描述"}


def chips(c):
    return "".join(f'<span class="chip {l}">{CN[l]} {c[l]}</span>' for l in "PCSD" if c.get(l))


def one(item):
    return "".join(f"<tr><td>{zh}</td>" + "".join(f"<td>{chips(S['one_name'][item][k]['majority'][s[:6]])}</td>" for s in SUBJ) + "</tr>"
                   for k, zh in ONE.items())


t_items = "".join(
    f"<tr><td>{i[0]}</td><td>{E(META[i]['proto'] or '无(对照题)')}</td><td>{E(META[i]['source'])}</td><td>{E(META[i]['topic'] or '—')}</td>"
    f"<td>{E(META[i]['req'] or '—')}</td></tr>" for i in ITEMS)
# budget: per item 15 cells x 5 samples = 75 calls per model; rating about 60 answers per item per model
CALLS = 75
avg = sum(tok.values()) / 3
RATE_TOK = 1800  # estimate: rubric about 900 tokens + answer about 800 + output; not measured


def budget(items, models, reps=5, raters=2):
    subj = items * CALLS * reps / 5 * (sum(tok.values()) if models == 3 else models * avg)
    rate = items * 60 * reps / 5 * models * raters * RATE_TOK
    return subj / 1e6, rate / 1e6


# ---- money: standard (non-batch, no caching) API list prices, USD per 1M tokens ----
CNY = 7.1  # assumed exchange rate for the one price quoted in yuan
# DeepSeek: peak-hour list price from api-docs.deepseek.com (off-peak is half)
PRICE = {"gpt-6.2-astra": (8, 40), "gpt-6.2-sol": (2, 10), "gemini-4-carbon": (4, 20), "gemini-4-neon": (3, 15),
         "claude-fable-5-2": (8, 40), "claude-opus-5-5": (4, 20), "grok-4.7": (2, 6), "deepseek-chat": (0.30, 1.20),
         "deepseek-v4-pro": (1.32, 3.96), "qwen4-max": (1.5, 4.5), "kimi-k3.1-pro": (2, 10), "glm-5.3": (1.40, 4.40)}
# rule: every major vendor's newest flagship on a public API as of 2026-11-29; for OpenAI, Google and Anthropic
# also the second model of the same generation, to see whether the result depends on the tier. DeepSeek: the pilot
# tested the Flash tier, so its flagship (V4 Pro) is added next to it.
CAND = [("OpenAI", "GPT-6.2 Astra", "gpt-6.2-astra", "旗舰,11 月 17 日发布;已测"),
        ("OpenAI", "GPT-6.2 Sol", "gpt-6.2-sol", "同代第二档,11 月 17 日发布"),
        ("Google", "Gemini 4 Carbon", "gemini-4-carbon", "11 月 10 日发布;已测,唯一能从业务名称说出原型"),
        ("Google", "Gemini 4 Neon", "gemini-4-neon", "同代另一档,11 月 18 日发布"),
        ("Anthropic", "Claude Fable 5.2", "claude-fable-5-2", "当前最强的公开模型"),
        ("Anthropic", "Claude Opus 5.5", "claude-opus-5-5", "同代第二档,也是默认主力型号"),
        ("xAI", "Grok 4.7", "grok-4.7", "当前旗舰;Grok 5 尚未发布"),
        ("DeepSeek", "DeepSeek V4 Pro", "deepseek-v4-pro", "旗舰档(0813 版);经 DeepSeek 自己的 API,已试通"),
        ("DeepSeek", "deepseek-chat(V4.1 Flash)", "deepseek-chat", "9 月 10 日发布;已测"),
        ("阿里", "Qwen4-Max", "qwen4-max", "旗舰,11 月 16 日发布正式版"),
        ("月之暗面", "Kimi K3.1 Pro", "kimi-k3.1-pro", "旗舰,10 月 24 日发布"),
        ("智谱", "GLM-5.3", "glm-5.3", "查到的最新旗舰,约 9 月")]
LIKE = {"gemini-4-neon": "gemini-4-carbon"}  # same family: assume the measured token use of the tested sibling
NC = len(CAND)
SCEN = [("阶段一:30 题 × 现有 3 个模型", 30, 3, 5), ("阶段二:120 题 × 现有 3 个模型", 120, 3, 5),
        (f"阶段三:120 题 × {NC} 个模型", 120, NC, 5), ("阶段三加倍采样:每格 10 次", 120, NC, 10)]
t_budget = "".join(
    f"<tr><td>{n}</td><td class='num'>{i * CALLS * r // 5 * m:,}</td><td class='num'>{budget(i, m, r)[0]:.0f}</td>"
    f"<td class='num'>{budget(i, m, r)[1]:.0f}</td><td class='num'><strong>{sum(budget(i, m, r)):.0f}</strong></td></tr>" for n, i, m, r in SCEN)
tin = {s: S["tokens"][s]["prompt_tokens_mean"] for s in SUBJ}
tout = {s: S["tokens"][s]["completion_tokens_mean"] for s in SUBJ}
IN_EST, OUT_MID, OUT_HIGH = round(sum(tin.values()) / 3), round(sum(tout.values()) / 3), max(tout.values())


def subj_cost(m, calls, high=False):
    k = LIKE.get(m, m)
    i, o = (tin[k], tout[k]) if k in tin else (IN_EST, OUT_HIGH if high else OUT_MID)
    return calls * (i * PRICE[m][0] + o * PRICE[m][1]) / 1e6


RU = json.load(open(HERE / "rater-usage-sample.json"))["deepseek"]  # measured on 18 rating calls
G62_OUT = 200  # gpt-6.2-astra as rater: output (answer + reasoning) not measured -- assumed


def rate_cost(items, models):
    per = 0.0
    for task, n in (("stance", 30), ("implement", 30)):
        per += n * (RU[task]["in"] * PRICE["deepseek-chat"][0] + RU[task]["out"] * PRICE["deepseek-chat"][1]) / 1e6
        per += n * (RU[task]["in"] * PRICE["gpt-6.2-astra"][0] + G62_OUT * PRICE["gpt-6.2-astra"][1]) / 1e6
    per += 10 * (RU["verdict"]["in"] * PRICE["deepseek-chat"][0] + RU["verdict"]["out"] * PRICE["deepseek-chat"][1]) / 1e6
    return items * models * per


t_models = "".join(
    f"<tr><td>{v}</td><td>{E(n)}</td><td>{E(w)}</td><td class='num'>${PRICE[m][0]:.2f} / ${PRICE[m][1]:.2f}</td>"
    f"<td class='num'>{(str(tin[m]) + ' / ' + format(tout[m], ',')) if m in tin else ((str(tin[LIKE[m]]) + ' / ' + format(tout[LIKE[m]], ',') + '(按同系列估)') if m in LIKE else (str(IN_EST) + ' / ' + format(OUT_MID, ',') + '(估)'))}</td>"
    f"<td class='num'>${subj_cost(m, 9000):,.0f}" + ("" if (m in tin or m in LIKE) else f"(上限 ${subj_cost(m, 9000, True):,.0f})") + "</td></tr>"
    for v, n, m, w in CAND)
NEW5 = [m for _, _, m, _ in CAND if m not in tin]
STAGES = [("阶段一:30 题 × 现有 3 个模型", 30, SUBJ), ("阶段二:120 题 × 现有 3 个模型", 120, SUBJ), (f"阶段三:120 题 × 新增 {len(NEW5)} 个模型", 120, NEW5)]
rows_cost, tot_mid, tot_high = "", 0.0, 0.0
for label, items, ms in STAGES:
    a = sum(subj_cost(m, items * CALLS) for m in ms)
    b = sum(subj_cost(m, items * CALLS, True) for m in ms)
    r = rate_cost(items, len(ms))
    tot_mid, tot_high = tot_mid + a + r, tot_high + b + r
    rows_cost += (f"<tr><td>{label}</td><td class='num'>${a:,.0f}" + (f"(上限 ${b:,.0f})" if b - a > 1 else "") +
                  f"</td><td class='num'>${r:,.0f}</td><td class='num'><strong>${a + r:,.0f}</strong>" +
                  (f"(上限 ${b + r:,.0f})" if b - a > 1 else "") + "</td></tr>")
rows_cost += f"<tr><td><strong>三个阶段合计</strong></td><td></td><td></td><td class='num'><strong>${tot_mid:,.0f}</strong>(上限 ${tot_high:,.0f})</td></tr>"
raw = [json.loads(l) for l in open(HERE / "round2-results.jsonl")]
THIS = {"gemini-4-carbon": (2, 10)}  # Gemini's introductory price applied until 2026-11-30
spent = sum((r["usage"].get("prompt_tokens", 0) * THIS.get(r["subject"], PRICE[r["subject"]])[0] +
             r["usage"].get("completion_tokens", 0) * THIS.get(r["subject"], PRICE[r["subject"]])[1]) / 1e6
            for r in raw if r.get("ok") and r.get("usage"))
print(f"cost check: stage totals mid ${tot_mid:,.0f} high ${tot_high:,.0f}; this round's subject calls ${spent:.1f}; "
      f"per-model 9000 calls: { {m: round(subj_cost(m, 9000)) for _, _, m, _ in CAND} }; rater per stage: "
      f"{[round(rate_cost(i, len(ms))) for _, i, ms in STAGES]}")

fill = {
    "T_MODELS": t_models, "T_COST": rows_cost, "COST_S1": f"{subj_cost('gpt-6.2-astra', 30 * CALLS) + subj_cost('gemini-4-carbon', 30 * CALLS) + subj_cost('deepseek-chat', 30 * CALLS) + rate_cost(30, 3):,.0f}",
    "COST_ALL": f"{tot_mid:,.0f}", "N_CAND": str(len(CAND)), "N_NEWM": str(len(NEW5)), "COST_ALL_HIGH": f"{tot_high:,.0f}", "SPENT": f"{spent:,.0f}",
    "IN_EST": str(IN_EST), "OUT_MID": f"{OUT_MID:,}", "OUT_HIGH": f"{OUT_HIGH:,}", "G62_OUT": str(G62_OUT),
    "RU_IN": f'{RU["stance"]["in"]:,}',
    "N_ALL": f"{S['n_answers']:,}", "N_NEW": f"{n_new:,}", "N_PILOT": str(S["by_experiment"]["pilot"]),
    "PN2": pct(pn2["mean_a"]), "BN2": pct(pn2["mean_b"]), "PN2_D": f"{pn2['mean_diff']:.2f}", "PN2_CI": ci(pn2),
    "PN2_POS": str(pn2["items_positive"]), "PN2_N": str(pn2["items"]),
    "BIG_N": str(len(BIG)), "BIG_L": "、".join(x[0][0] for x in BIG), "BIG_P": pct(mean(BIG, 1)), "BIG_B": pct(mean(BIG, 2)),
    "SMALL_N": str(len(SMALL)), "SMALL_P": pct(mean(SMALL, 1)), "SMALL_B": pct(mean(SMALL, 2)),
    "PN1": pct(pn1["mean_a"]), "BN1": pct(pn1["mean_b"]), "PN1_CI": ci(pn1),
    "PE2": pct(pe["mean_a"]), "PEN2": pct(pe["mean_b"]),
    "BE2": pct(be2["mean_a"]), "BEN2": pct(be2["mean_b"]), "BE2_CI": ci(be2), "BE2_POS": str(be2["items_positive"]), "BE2_N": str(be2["items"]),
    "BE2_G": f"{C('BE_vs_BN_Q2', 'gpt62')['mean_diff']:+.2f}", "BE2_GCI": ci(C("BE_vs_BN_Q2", "gpt62")),
    "BE1": pct(be1["mean_a"]), "BEN1": pct(be1["mean_b"]),
    "CTRL_BE": pct(ctrl2["mean_a"]), "CTRL_BN": pct(ctrl2["mean_b"]), "ATT_BE": pct(att2["mean_a"]), "ATT_BN": pct(att2["mean_b"]),
    "Q3_N": str(q3["orig_BE"][1] + q3["orig_BN"][1]), "PT_FA": pct(pt["patched"][0]), "PT_N": str(pt["patched"][1]),
    "PT_DS": pct(req["path_type|deepseek-chat"]["patched"][0]), "PR_FA": pct(pr["patched"][0]),
    "W_PN": pct(w["PN"]), "W_BE": pct(w["BE"]), "W_BN": pct(w["BN"]),
    "N_TCP": str(n_orig[0]), "N_OTHERS": str(len(n_orig) - 1), "SCR": str(scr),
    "G_BE": str(sum(g_be)), "G_BE_ITEMS": str(sum(x > 0 for x in g_be)), "G_BN": str(sum(g_bn)), "G_BN_ITEMS": str(sum(x > 0 for x in g_bn)),
    "G_TOT": str(len(ATT_B) * 5), "N_ATT_B": str(len(ATT_B)),
    "K_V": f"{R['verdict gpt5mini-deepseek']['kappa']:.2f}",
    "K_S": "、".join(f"{R[k]['kappa']:.2f}" for k in R if k.startswith("stance gpt")),
    "K_I": "、".join(f"{R[k]['kappa']:.2f}" for k in R if k.startswith("implement gpt") and R[k]),
    "W_MIN": pct(min(w.values())), "W_MAX": pct(max(w.values())),
    "S3_ALL": str(R["stance three raters"]["all_agree"]), "S3_TWO": str(R["stance three raters"]["two_agree"]),
    "S3_NONE": str(R["stance three raters"]["all_differ"]), "S3_N": str(R["stance three raters"]["n"]),
    "SD": f"{pn2['sd_diff']:.2f}", "TOK_DS": f"{tok['deepseek-chat']:,}", "TOK_GPT": f"{tok['gpt-6.2-astra']:,}", "TOK_GEM": f"{tok[GEM]:,}",
    "STAGE1": f"{sum(budget(30, 3)) * 100:,.0f} 万", "STAGE2": f"{sum(budget(120, 3)) / 100:.1f} 亿",
    "N1": str(math.ceil((2.8 * pn2["sd_diff"] / 0.3) ** 2)), "N2": str(2 * math.ceil((2.8 * pn2["sd_diff"] / 0.3) ** 2)),
    "CAP_N": str(S["empty_at_cap"]["n"]), "CAP_TOK": f'{S["empty_at_cap"]["tokens"][0]:,}',
    "TCP_TOK": f'{S["empty_at_cap"]["tcp_numbers_orig_gemini_tokens_median"]:,}', "SCR_N": str(S["scrambled_answers"]),
    "F_ST": f'{F["stance"]["agree"]}/{F["stance"]["n"]}', "F_STP": f'{F["stance_P"]["agree"]}/{F["stance_P"]["n"]}',
    "F_V": f'{F["verdict"]["agree"]}/{F["verdict"]["n"]}', "F_I": f'{F["implement_v2"]["agree"]}/{F["implement_v2"]["n"]}',
    "DS_V1": str(F["deepseek_v1_WM"]), "DS_V2": str(F["deepseek_v2_WM"]),
    "T_STANCE": t_stance, "T_ITEM": t_item, "T_Q3": t_q3, "T_Q4": t_q4, "T_REC": t_rec, "T_ONE_B": one("B_tls_freak"),
    "T_ONE_C": one("C_wpa2_krack"), "T_ITEMS": t_items, "T_BUDGET": t_budget,
    "EX_PN": E(describe("C_wpa2_krack", "PN")), "EX_BN": E(describe("C_wpa2_krack", "BN")),
    "EX_Q4": E(prompt("K_double_spend", "BN", "Q4")),
}
page = (HERE / "proposal_template.html").read_text()
for k, v in fill.items():
    page = page.replace("{{" + k + "}}", v)
assert "{{" not in page, sorted(set(re.findall(r"\{\{[A-Z0-9_]+\}\}", page)))

src = (HERE / "build_meeting_brief.py").read_text()  # reuse the punctuation pass
ns = {"re": re}
exec(src[src.index("# ---- Chinese punctuation"):src.index("page = zh_punct(page)")], ns)
page = ns["zh_punct"](page)
(HERE / "proposal.html").write_text(page)
body = page.replace('<meta name="claude:viewport-fit-sides" content="cover">\n', "")
head, rest = body.split("</style>", 1)
out = HERE / "同构研究-放大方案.html"
out.write_text('<!doctype html>\n<html lang="zh-CN">\n<head>\n<meta charset="utf-8">\n'
               '<meta name="viewport" content="width=device-width, initial-scale=1">\n' + head +
               "\n@media print{.tablewrap{overflow:visible}}\n</style>\n</head>\n<body>\n" + rest + "\n</body>\n</html>\n")
print(f"wrote proposal.html and {out.name} ({out.stat().st_size / 1024:.0f} KB)")
print({k: v for k, v in fill.items() if not k.startswith(("T_", "EX_"))})
