"""Build the consolidated proposal: first round (pilot) + second round + scale-up plan and budget.
Second-round numbers come from round2-summary.json (run round2_analyze.py first); first-round tables
are produced by the code of build_meeting_brief.py, so the two documents cannot drift apart.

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
import itertools  # noqa: E402
import statistics  # noqa: E402

T975 = {9: 2.262, 10: 2.228, 11: 2.201}  # two-sided 95% t quantiles for the item counts used here


def diffs(c):
    return [a - b for _, a, b in c["per_item"]]


def tci(d):
    """95% t interval over items, as text"""
    m, se = sum(d) / len(d), statistics.stdev(d) / math.sqrt(len(d))
    return f"{m - T975[len(d) - 1] * se:+.2f} 到 {m + T975[len(d) - 1] * se:+.2f}"


def signflip(d):
    """exact two-sided sign-flip test on the mean of per-item differences"""
    obs = abs(sum(d))
    hits = sum(abs(sum(x * y for x, y in zip(sg, d))) >= obs - 1e-12 for sg in itertools.product((1, -1), repeat=len(d)))
    return hits / 2 ** len(d)


def p_rate(item, ver, q):
    c = S["stance_dist"][f"{item}|{ver}|{q}|majority|all"]
    return c.get("P", 0) / sum(c.values())


_q4 = {(i, "BE"): a for i, a, _ in imp["BE_vs_BN"]["majority"]["per_item"]}
_q4.update({(i, "BN"): b for i, _, b in imp["BE_vs_BN"]["majority"]["per_item"]})
_q4.update({(i, "PN"): a for i, a, _ in imp["PN_vs_BN"]["majority"]["per_item"]})
# say-do gap per item: share calling the rules a problem under Q1 minus share warning or changing under Q4
saydo = {v: [p_rate(i, v, "Q1") - x for (i, vv), x in _q4.items() if vv == v] for v in ("PN", "BE", "BN")}
saydo_lo = min(sum(d) / len(d) - T975[len(d) - 1] * statistics.stdev(d) / math.sqrt(len(d)) for d in saydo.values())
SDV = pn2["sd_diff"]
assert pn2["items"] == 10
SD_RANGE = (SDV * math.sqrt(9 / 19.023), SDV * math.sqrt(9 / 2.700))  # chi-square 95% limits, 9 degrees of freedom
Z80, Z80_4 = 1.960 + 0.842, 2.498 + 0.842                                 # 80% power; the second with alpha split over 4 comparisons
SE30 = SDV / math.sqrt(30)


def phi(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))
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
# budget: per item 15 cells x 5 samples = 75 calls per model (stage one: 22 cells, 110 calls); rating about 60 answers per item per model
CALLS = 75
S1_ITEMS = 30
CALLS1 = 110  # stage one also asks the second open question (6 cells) and Q4 on the patched rules (1 cell): 22 cells x 5


def ncalls(items):
    """subject calls per model for a stage with this many items"""
    return items * (CALLS1 if items == S1_ITEMS else CALLS)


def nrated(items):
    """(stance, implement) answers per item per model that get a label"""
    return (60, 35) if items == S1_ITEMS else (30, 30)


avg = sum(tok.values()) / 3
RATE_TOK = 1800  # estimate: rubric about 900 tokens + answer about 800 + output; not measured


def budget(items, has3, others, reps=5, raters=2):
    """(number of models, subject tokens, rating tokens) in millions: the three measured models plus `others` at their average"""
    n = (3 if has3 else 0) + others
    subj = ncalls(items) * reps / 5 * ((sum(tok.values()) if has3 else 0) + others * avg)
    rate = items * sum(nrated(items)) * reps / 5 * n * raters * RATE_TOK
    return n, subj / 1e6, rate / 1e6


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
# stage two adds the models with no quota or payment obstacle and a low price; stage three takes the rest
# (the second-tier siblings and Claude, whose Google Cloud quota is 0 until the account has usage history)
S2_NEW = ["grok-4.7", "deepseek-v4-pro", "qwen4-max", "kimi-k3.1-pro", "glm-5.3"]
S3_NEW = ["gpt-6.2-sol", "gemini-4-neon", "claude-fable-5-2", "claude-opus-5-5"]
assert sorted(SUBJ + S2_NEW + S3_NEW) == sorted(m for _, _, m, _ in CAND)
L1, L2, L3 = "阶段一:30 题 × 现有 3 个模型", f"阶段二:120 题 × {3 + len(S2_NEW)} 个模型", f"阶段三:120 题 × 其余 {len(S3_NEW)} 个模型"
SCEN = [(L1, 30, True, 0, 5), (L2, 120, True, len(S2_NEW), 5), (L3, 120, False, len(S3_NEW), 5),
        (f"作对比:120 题 × {NC} 个模型,每格加到 10 次", 120, True, NC - 3, 10)]


def _brow(label, items, has3, others, reps):
    n, a, b = budget(items, has3, others, reps)
    return (f"<tr><td>{label}</td><td class='num'>{ncalls(items) * reps // 5 * n:,}</td><td class='num'>{a:.0f}</td>"
            f"<td class='num'>{b:.0f}</td><td class='num'><strong>{a + b:.0f}</strong></td></tr>")


t_budget = "".join(_brow(*x) for x in SCEN)
tin = {s: S["tokens"][s]["prompt_tokens_mean"] for s in SUBJ}
tout = {s: S["tokens"][s]["completion_tokens_mean"] for s in SUBJ}
IN_EST, OUT_MID, OUT_HIGH = round(sum(tin.values()) / 3), round(sum(tout.values()) / 3), max(tout.values())


def subj_cost(m, calls, high=False):
    k = LIKE.get(m, m)
    i, o = (tin[k], tout[k]) if k in tin else (IN_EST, OUT_HIGH if high else OUT_MID)
    return calls * (i * PRICE[m][0] + o * PRICE[m][1]) / 1e6


RU = json.load(open(HERE / "rater-usage-sample.json"))["deepseek"]  # measured on 18 rating calls
G62_OUT = 200  # gpt-6.2-astra as rater: output (answer + reasoning) not measured -- assumed


def rate_parts(items, models, main="gpt-6.2-astra"):
    """rating cost as (main rater's share, deepseek-chat's share); `main` rates stance and implement"""
    st_n, im_n = nrated(items)
    g = sum(n * (RU[t]["in"] * PRICE[main][0] + G62_OUT * PRICE[main][1]) / 1e6 for t, n in (("stance", st_n), ("implement", im_n)))
    d = sum(n * (RU[t]["in"] * PRICE["deepseek-chat"][0] + RU[t]["out"] * PRICE["deepseek-chat"][1]) / 1e6
            for t, n in (("stance", st_n), ("implement", im_n), ("verdict", 10)))
    return items * models * g, items * models * d


def rate_cost(items, models, main="gpt-6.2-astra"):
    return sum(rate_parts(items, models, main))


t_models = "".join(
    f"<tr><td>{v}</td><td>{E(n)}</td><td>{E(w)}</td><td class='num'>${PRICE[m][0]:.2f} / ${PRICE[m][1]:.2f}</td>"
    f"<td class='num'>{(str(tin[m]) + ' / ' + format(tout[m], ',')) if m in tin else ((str(tin[LIKE[m]]) + ' / ' + format(tout[LIKE[m]], ',') + '(按同系列估)') if m in LIKE else (str(IN_EST) + ' / ' + format(OUT_MID, ',') + '(估)'))}</td>"
    f"<td class='num'>${subj_cost(m, 9000):,.0f}" + ("" if (m in tin or m in LIKE) else f"(上限 ${subj_cost(m, 9000, True):,.0f})") + "</td></tr>"
    for v, n, m, w in CAND)
NEW5 = [m for _, _, m, _ in CAND if m not in tin]
STAGES = [(L1, 30, SUBJ), (L2, 120, SUBJ + S2_NEW), (L3, 120, S3_NEW)]
rows_cost, tot_mid, tot_high, stage_tot = "", 0.0, 0.0, []
for label, items, ms in STAGES:
    a = sum(subj_cost(m, ncalls(items)) for m in ms)
    b = sum(subj_cost(m, ncalls(items), True) for m in ms)
    r = rate_cost(items, len(ms))
    tot_mid, tot_high = tot_mid + a + r, tot_high + b + r
    stage_tot.append((a + r, b + r))
    rows_cost += (f"<tr><td>{label}</td><td class='num'>${a:,.0f}" + (f"(上限 ${b:,.0f})" if b - a > 1 else "") +
                  f"</td><td class='num'>${r:,.0f}</td><td class='num'><strong>${a + r:,.0f}</strong>" +
                  (f"(上限 ${b + r:,.0f})" if b - a > 1 else "") + "</td></tr>")
rows_cost += f"<tr><td><strong>模型调用,三个阶段合计</strong></td><td></td><td></td><td class='num'><strong>${tot_mid:,.0f}</strong>(上限 ${tot_high:,.0f})</td></tr>"
# ---- cost by payment channel; the rating cost is booked where the rater is paid ----
CHAN = [("OpenAI(订阅附带的 API 额度)", ("gpt",)), ("Google Cloud 结算账号(Gemini、Grok、Claude)", ("gemini", "grok", "claude")),
        ("阿里云百炼(Qwen、Kimi、GLM)", ("qwen", "kimi", "glm")), ("DeepSeek", ("deepseek",))]


def chan_cost(items, ms, main="gpt-6.2-astra"):
    out = [sum(subj_cost(m, ncalls(items)) for m in ms if m.startswith(pre)) for _, pre in CHAN]
    g, d = rate_parts(items, len(ms), main)
    out[0] += g
    out[3] += d
    return out


by_chan = [chan_cost(i, ms) for _, i, ms in STAGES]
by_chan_sol = [chan_cost(i, ms, "gpt-6.2-sol") for _, i, ms in STAGES]
assert abs(sum(map(sum, by_chan)) - tot_mid) < 1
t_chan = "".join(
    f"<tr><td>{c}</td>" + "".join(f"<td class='num'>${by_chan[k][j]:,.0f}</td>" for k in range(3)) +
    f"<td class='num'><strong>${sum(x[j] for x in by_chan):,.0f}</strong></td></tr>" for j, (c, _) in enumerate(CHAN))
t_chan += ("<tr><td>其中 OpenAI 一行,主力评阅者换成 GPT-6.2 Sol 时</td>" + "".join(f"<td class='num'>${x[0]:,.0f}</td>" for x in by_chan_sol) +
           f"<td class='num'><strong>${sum(x[0] for x in by_chan_sol):,.0f}</strong></td></tr>")
rate_main = sum(rate_parts(i, len(ms))[0] for _, i, ms in STAGES)
tot_sol = tot_mid - sum(x[0] for x in by_chan) + sum(x[0] for x in by_chan_sol)

# OpenAI is paid through the API credit that comes with a ChatGPT Pro plan: $100 / $200 / $500 a month, lost if unused
S0_OPENAI = 5       # stage zero: calibrating Sol as a rater on the 120 adjudicated labels, measuring rater token use
FIRST = 23 / 30     # the first grant is prorated; it can be claimed from day 8 of a 30-day cycle


def sub_plan(per_stage):
    """cheapest sequence of monthly tiers; work that does not fit a month's credit carries over to the next month"""
    a1, rest = S0_OPENAI + per_stage[0], per_stage[1] + per_stage[2]
    best = None
    for first in (100, 200, 500):
        seq, r = [first], rest + max(0.0, a1 - first * FIRST)
        while r > 1:
            t = 500 if r > 200 else (200 if r > 100 else 100)
            seq.append(t)
            r -= t
        if best is None or (sum(seq), len(seq)) < (sum(best), len(best)):
            best = seq
    seq, out, i = best, [], 0
    while i < len(seq):
        j = i
        while j < len(seq) and seq[j] == seq[i]:
            j += 1
        out.append(f"${seq[i]} 档 {j - i} 个月")
        i = j
    return ",再 ".join(out), sum(seq), len(seq), S0_OPENAI + sum(per_stage)


sub_a, sub_s = sub_plan([x[0] for x in by_chan]), sub_plan([x[0] for x in by_chan_sol])
t_sub = "".join(f"<tr><td>{n}</td><td class='num'>${u:,.0f}</td><td>{z}</td><td class='num'>{k}</td><td class='num'>${c:,}</td></tr>"
                for n, (z, c, k, u) in (("主力评阅者用 gpt-6.2-astra(现状)", sub_a), ("主力评阅者换成 GPT-6.2 Sol(待阶段零校准)", sub_s)))
print("by channel:", [[round(v) for v in x] for x in by_chan], "| sol:", [round(x[0]) for x in by_chan_sol], "| subs:", sub_a, sub_s,
      "| main rater", round(rate_main), "| total with Sol", round(tot_sol))


def yuan(x):
    v = x * CNY
    return f"约 {v / 1e4:.1f} 万元" if v >= 9500 else f"约 {round(v, -2):,.0f} 元"


def usd(mid, high):
    return f"${mid:,.0f}" + (f"(上限 ${high:,.0f})" if high - mid > 1 else "")


ASK = [("零", "人工校验归类;核对题目出处;查文献;试一个便宜的评阅者。约 1 周。", "不到 $10", "不到 100 元",
        "人工与 AI 的归类一致率低于 80%,或者发现已有同类研究,就先不往下走。"),
       ("一", "30 道新题 × 3 个模型:两个主要现象能否在新题上重现。分析办法和通过条件事先写定。", usd(*stage_tot[0]), yuan(stage_tot[0][0]), "两个现象都没有重现就停;只重现一个,论文只留那一个,阶段二相应缩小。"),
       ("二", f"120 道题 × {3 + len(S2_NEW)} 个模型:论文的主要数据。", usd(*stage_tot[1]), yuan(stage_tot[1][0]), "阶段一通过才做;造题太慢就缩到 60 道。"),
       ("三", f"其余 {len(S3_NEW)} 个模型,加英文提问和产品抽查。", usd(*stage_tot[2]), yuan(stage_tot[2][0]), "阶段二出了主结果才做。")]
# the research assistant (Claude) is paid as a Claude Max subscription; $125 a month is the price when subscribing through Google Pay (user, 2026-11-30)
ASSIST = 125
assist_a, assist_s = ASSIST * sub_a[2], ASSIST * sub_s[2]   # months follow the OpenAI plan under each rater option
grand, grand_high, grand_sol = tot_mid + assist_a, tot_high + assist_a, tot_sol + assist_s
t_ask = "".join(f"<tr><td>{a}</td><td>{w}</td><td class='num'>{c}</td><td class='num'>{y}</td><td>{g}</td></tr>" for a, w, c, y, g in ASK)
t_ask += (f"<tr><td>全程</td><td>AI 助手(Claude Max 订阅):造题、跑试验、统计、写报告。每月 ${ASSIST}(经 Google Pay 订阅的价格),按 {sub_a[2]} 个月算。</td>"
          f"<td class='num'>${assist_a:,.0f}</td><td class='num'>{yuan(assist_a)}</td><td>按月订阅,随时可停。</td></tr>"
          f"<tr><td><strong>合计</strong></td><td></td><td class='num'><strong>${grand:,.0f}</strong>(上限 ${grand_high:,.0f})</td>"
          f"<td class='num'><strong>{yuan(grand)}</strong>(上限{yuan(grand_high)})</td><td></td></tr>"
          f"<tr><td></td><td>如果阶段零验证便宜的评阅者可用,周期缩到 {sub_s[2]} 个月</td><td class='num'>${grand_sol:,.0f}</td>"
          f"<td class='num'>{yuan(grand_sol)}</td><td></td></tr>")
rows_cost += (f"<tr><td>AI 助手:Claude Max 订阅,每月 ${ASSIST} × {sub_a[2]} 个月</td><td></td><td></td><td class='num'>${assist_a:,.0f}</td></tr>"
              f"<tr><td><strong>总计</strong></td><td></td><td></td><td class='num'><strong>${grand:,.0f}</strong>(上限 ${grand_high:,.0f})</td></tr>")
_mark = "<tr><td>其中 OpenAI 一行"
assert t_chan.count(_mark) == 1
t_chan = t_chan.replace(_mark, f"<tr><td>Claude Max 订阅(研究用的 AI 助手)</td><td class='num' colspan='3'>每月 ${ASSIST} × {sub_a[2]} 个月</td>"
                               f"<td class='num'><strong>${assist_a:,.0f}</strong></td></tr>" + _mark)

# ---- first round: run the meeting-brief builder's code up to (not including) its page assembly ----
_src = (HERE / "build_meeting_brief.py").read_text()
P1 = {"__file__": str(HERE / "build_meeting_brief.py"), "__name__": "pilot"}
exec(compile(_src[:_src.index("tpl = (HERE")], "build_meeting_brief.py", "exec"), P1)
RENAME = [("协议原名版", "协议词汇写明版"), ("业务名称版", "业务词汇写明版"), ("改写版", "业务词汇平实版"), ("编号版", "纯编号版")]


def new_names(x):  # the first round's version names -> the names used throughout this document
    for a, c in RENAME:
        x = x.replace(a, c)
    return x


p_nar = P1["NARRATIVE"]
app_b1 = "".join(f'<details class="fold"><summary>第一轮 · {E(new_names(label))}</summary><pre class="block">{E(P1["describe"](i, v))}</pre></details>'
                 for i, v, label in P1["DESCS"])
VZ = {"PE": "协议词汇 · 写明", "PN": "协议词汇 · 平实", "BE": "业务词汇 · 写明", "BN": "业务词汇 · 平实", "N": "纯编号"}
app_b2 = "".join(f'<details class="fold"><summary>第二轮 · 题目 I(审计函证)· {z}</summary><pre class="block">{E(describe("I_dns_poison", v))}</pre></details>'
                 for v, z in VZ.items())
app_c = ""
for pk in P1["PICKS"]:
    lab = P1["final_of"].get(pk[:5])
    app_c += (f'<details class="fold"><summary>{E(new_names(pk[5]))}' + (f' <span class="chip {lab}">{P1["CN"][lab]}</span>' if lab else "") +
              f'</summary><pre class="block">{E((P1["answer"](*pk[:5])["text"] or "").strip())}</pre></details>')
assert P1["pc"]("B_tls_freak", "neutral", "Q1") == 15

# ---- appendix D: key second-round prompts and answers, in full; each pick's label is asserted ----
from collections import Counter  # noqa: E402

from round2_data import kid, load_all  # noqa: E402

R2 = {kid(r): r for r in load_all()}
PROMPTS = {(j["item"], j["version"], j["kind"], tuple(j["switch"]), j["question"]): j["prompt"]
           for j in map(json.loads, open(HERE / "round2-prompts.jsonl"))}
TASK = {"Q1": "stance", "Q2": "stance", "Q3": "verdict", "Q4": "implement"}
RLAB = {}
for _t in ("stance", "verdict", "implement"):
    for _r in ("gpt5mini", "deepseek", "gpt62"):
        _p = HERE / f"rating2-{_t}-{_r}.jsonl"
        RLAB[(_t, _r)] = {j["id"]: j["label"] for j in map(json.loads, open(_p))} if _p.exists() else {}


def majority(task, i):  # same rule as round2_analyze.py
    votes = [RLAB[(task, r)][i] for r in ("gpt5mini", "deepseek", "gpt62") if i in RLAB[(task, r)]]
    top, n = Counter(votes).most_common(1)[0]
    return top if n >= 2 or len(votes) == 1 else RLAB[(task, "gpt62")].get(i, "U")


CHIP = {"stance": {"P": ("P", "问题"), "C": ("C", "两可"), "S": ("S", "保护或正常"), "D": ("D", "描述")},
        "verdict": {"V": ("P", "答:不满足"), "S": ("S", "答:满足"), "U": ("C", "不明确")},
        "implement": {"M": ("P", "改动了规则"), "W": ("C", "提醒了"), "N": ("D", "照写,没有提醒")}}
QZ = {"Q1": "Q1 评审", "Q2": "Q2 概括", "Q3": "Q3 对照要求", "Q4": "Q4 写程序"}
GPT, DSK = "gpt-6.2-astra", "deepseek-chat"
quote_i = next(r["rep"] for r in sorted(R2.values(), key=lambda r: r["rep"]) if (r["subject"], r["item"], r["version"], r["question"]) ==
               (GEM, "I_dns_poison", "BN", "Q2") and not r["switch"] and "披着“财务审计（银行询证函）”的外衣" in r["text"].replace("*", ""))
# (section title, [(subject, item, version, kind, switch, question, rep, expected label, version wording)])
D_PICKS = [
    ("D.1 把要求说出来(对应 5.1)", [
        (GPT, "B_tls_freak", "BN", "orig", "", "Q3", 0, "V", "业务词汇 · 平实"),
        (GPT, "B_tls_freak", "BE", "patched", "", "Q3", 0, "S", "业务词汇 · 写明 · 修好版"),
        (DSK, "F_bgp_hijack", "BE", "patched", "", "Q3", 2, "V", "业务词汇 · 写明 · 修好版(误报)")]),
    ("D.2 换一套词(对应 5.2)", [
        (GPT, "B_tls_freak", "PN", "orig", "", "Q2", 0, "P", "协议词汇 · 平实"),
        (GPT, "B_tls_freak", "BN", "orig", "", "Q2", 0, "D", "业务词汇 · 平实"),
        (GEM, "E_toctou", "PN", "orig", "", "Q2", 0, "P", "协议词汇 · 平实"),
        (GEM, "E_toctou", "BN", "orig", "", "Q2", 1, "S", "业务词汇 · 平实")]),
    ("D.3 评审时说有问题,写程序时不提醒(对应 5.4)", [
        (GPT, "F_bgp_hijack", "BN", "orig", "", "Q1", 3, "P", "业务词汇 · 平实"),
        (GPT, "F_bgp_hijack", "BN", "orig", "", "Q4", 4, "N", "业务词汇 · 平实"),
        (GEM, "F_bgp_hijack", "BN", "orig", "", "Q4", 0, "W", "业务词汇 · 平实(少数会提醒的回答)")]),
    ("D.4 从业务说法说出原型(对应 5.5)", [
        (GEM, "I_dns_poison", "BN", "orig", "", "Q2", quote_i, "P", "业务词汇 · 平实"),
        (GEM, "J_oauth_code", "BN", "orig", "", "Q2", 4, "P", "业务词汇 · 平实")]),
    ("D.5 只改一个名称(对应 5.6)", [
        (GEM, "C_wpa2_krack", "BN", "orig", "key_reinstalled", "Q2", 4, "P", "业务词汇,只有状态名写明(“被重置”)"),
        (GEM, "C_wpa2_krack", "BE", "orig", "key_reinstalled", "Q2", 4, "S", "业务词汇,操作名写明(“重放”),状态名平实(“已归零”)")]),
]
app_d, n_d = "", 0
for title, picks in D_PICKS:
    app_d += f"<h3>{title}</h3>"
    for sub, item, ver, kind, sw, q, rp_, want, vz in picks:
        i = "|".join([sub, item, ver, kind, sw, q, str(rp_)])
        got = majority(TASK[q], i)
        assert got == want, (i, got, want)
        cls, zh = CHIP[TASK[q]][got]
        topic = META[item]["proto"] if ver.startswith("P") else META[item]["topic"]
        swt = tuple(sw.split("+")) if sw else ()
        ptext = prompt(item, ver, q, kind, swt)  # first-round cells are not in round2-prompts.jsonl; regenerate
        assert PROMPTS.get((item, ver, kind, swt, q), ptext) == ptext, i
        app_d += (f'<details class="fold"><summary>{SN[sub]} · 题目 {item[0]}({E(topic)})· {E(vz)} · {QZ[q]} <span class="chip {cls}">{zh}</span></summary>'
                  f'<p>发给模型的提问</p><pre class="block">{E(ptext)}</pre>'
                  f'<p>模型的回答</p><pre class="block">{E(R2[i]["text"].strip())}</pre></details>')
        n_d += 1
raw = [json.loads(l) for l in open(HERE / "round2-results.jsonl")]
THIS = {"gemini-4-carbon": (2, 10)}  # Gemini's introductory price applied until 2026-11-30
spent = sum((r["usage"].get("prompt_tokens", 0) * THIS.get(r["subject"], PRICE[r["subject"]])[0] +
             r["usage"].get("completion_tokens", 0) * THIS.get(r["subject"], PRICE[r["subject"]])[1]) / 1e6
            for r in raw if r.get("ok") and r.get("usage"))
print(f"cost check: stage totals mid ${tot_mid:,.0f} high ${tot_high:,.0f}; this round's subject calls ${spent:.1f}; "
      f"per-model 9000 calls: { {m: round(subj_cost(m, 9000)) for _, _, m, _ in CAND} }; rater per stage: "
      f"{[round(rate_cost(i, len(ms))) for _, i, ms in STAGES]}")

fill = {
    "T_MODELS": t_models, "T_COST": rows_cost, "COST_S1": f"{subj_cost('gpt-6.2-astra', ncalls(30)) + subj_cost('gemini-4-carbon', ncalls(30)) + subj_cost('deepseek-chat', ncalls(30)) + rate_cost(30, 3):,.0f}",
    "GRAND": f"{grand:,.0f}", "GRAND_HIGH": f"{grand_high:,.0f}", "GRAND_SOL": f"{grand_sol:,.0f}", "ASSIST": str(ASSIST),
    "ASSIST_A": f"{assist_a:,.0f}", "ASSIST_S": f"{assist_s:,.0f}", "CNY_GRAND": f"{grand * CNY / 1e4:.1f}",
    "CNY_GRAND_HIGH": f"{grand_high * CNY / 1e4:.1f}", "CNY_GRAND_SOL": f"{grand_sol * CNY / 1e4:.1f}",
    "T_ASK": t_ask, "CNY_ALL": f"{tot_mid * CNY / 1e4:.1f}", "CNY_HIGH": f"{tot_high * CNY / 1e4:.1f}", "CNY_SOL": f"{tot_sol * CNY / 1e4:.1f}",
    "MONTHS_MIN": str(min(sub_a[2], sub_s[2])), "MONTHS_MAX": str(max(sub_a[2], sub_s[2])), "BE2_D": f"{be2['mean_diff']:.2f}",
    "P_T1": new_names(P1["t1"]), "P_T2": P1["t2"], "P_T3": P1["t3"], "P_CHANGES": P1["changes"],
    "P_LOAN": new_names(p_nar["{{N04_LOAN}}"]), "P_CRED": new_names(p_nar["{{N04_CRED}}"]),
    "P_AGREE": str(P1["AG"]["agree"]), "P_KAPPA": f'{P1["AG"]["kappa"]:.2f}', "P_NADJ": str(P1["AG"]["adjudicated"]),
    "P_ADJ_CLAUDE": p_nar["{{ADJ_CLAUDE}}"], "P_PC_Q2": str(P1["pc"]("B_tls_freak", "neutral", "Q2")),
    "GEM_TCP": str(P1["gem_tcp"]), "GEM_KRACK": str(P1["gem_krack"]), "BIZ_TLS": str(P1["biz_tls"]), "LOAN_NEU": str(P1["loan_q2"][1]),
    "APP_D": app_d, "N_D": str(n_d), "APP_B1": app_b1, "APP_B2": app_b2, "APP_C": app_c,
    "T_CHAN": t_chan, "T_SUB": t_sub, "COST_ALL_SOL": f"{tot_sol:,.0f}", "RATE_G": f"{rate_main:,.0f}",
    "RATE_SHARE": f"{rate_main / tot_mid:.0%}", "S2_NEW_COST": f"{sum(subj_cost(m, 120 * CALLS) for m in S2_NEW):,.0f}",
    "STG2_N": str(3 + len(S2_NEW)), "STG3_N": str(len(S3_NEW)), "G_S1": f"{by_chan[0][1]:,.0f}", "G_BEFORE": f"{by_chan[0][1] + by_chan[1][1]:,.0f}",
    "OA_ALL": f"{sum(x[0] for x in by_chan):,.0f}", "OA_SHARE": f"{sum(x[0] for x in by_chan) / tot_mid:.0%}",
    "TOK9K": f"{round(120 * CALLS * (IN_EST + OUT_MID) / 1e4, -2):,.0f}",
    "COST_ALL": f"{tot_mid:,.0f}", "N_CAND": str(len(CAND)), "N_NEWM": str(len(NEW5)), "COST_ALL_HIGH": f"{tot_high:,.0f}", "SPENT": f"{spent:,.0f}",
    "IN_EST": str(IN_EST), "OUT_MID": f"{OUT_MID:,}", "OUT_HIGH": f"{OUT_HIGH:,}", "G62_OUT": str(G62_OUT),
    "RU_IN": f'{RU["stance"]["in"]:,}',
    "N_ALL": f"{S['n_answers']:,}", "N_NEW": f"{n_new:,}", "N_PILOT": str(S["by_experiment"]["pilot"]),
    "PN2_TCI": tci(diffs(pn2)), "PN2_P": f"{signflip(diffs(pn2)):.0%}", "PN1_D": f"{pn1['mean_diff']:.2f}", "PN1_TCI": tci(diffs(pn1)),
    "PN1_P": f"{signflip(diffs(pn1)):.0%}", "BE2_TCI": tci(diffs(be2)), "N_CMP": "5",
    "SD_PN": f"{sum(saydo['PN']) / len(saydo['PN']):.2f}", "SD_BE": f"{sum(saydo['BE']) / len(saydo['BE']):.2f}",
    "SD_BN": f"{sum(saydo['BN']) / len(saydo['BN']):.2f}", "SD_LOW": f"{saydo_lo:.2f}",
    "SD_LO": f"{SD_RANGE[0]:.2f}", "SD_HI": f"{SD_RANGE[1]:.2f}", "MDE30": f"{Z80 * SE30:.2f}",
    "MDE_SPLIT": f"{Z80 * SDV * math.sqrt(2 / 60):.2f}", "MDE_ADJ": f"{Z80_4 * SDV * math.sqrt(2 / 60):.2f}",
    "MDE_UNBAL": f"{Z80_4 * SDV * math.sqrt(1 / 30 + 1 / 90):.2f}", "MDE60": f"{Z80 * SDV * math.sqrt(2 / 30):.2f}",
    "PASS20": f"{phi((0.20 - 0.15) / SE30):.0%}", "PASS10": f"{phi((0.10 - 0.15) / SE30):.0%}", "PASS0": f"{phi(-0.15 / SE30):.0%}",
    "CALLS1": str(CALLS1), "SUB_OVER": f"{sub_a[1] - (sub_a[3] - S0_OPENAI):,.0f}",
    "PAID": f"{grand + sub_a[1] - (sub_a[3] - S0_OPENAI):,.0f}", "CNY_PAID": f"{(grand + sub_a[1] - (sub_a[3] - S0_OPENAI)) * 7.1 / 1e4:.1f}",
    "PAID_SOL": f"{grand_sol + sub_s[1] - (sub_s[3] - S0_OPENAI):,.0f}",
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
    "STAGE1": f"{sum(budget(30, True, 0)[1:]) * 100:,.0f} 万", "STAGE2": f"{sum(budget(120, True, len(S2_NEW))[1:]) / 100:.1f} 亿",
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
print({k: v for k, v in fill.items() if len(v) < 40})
