"""Build the paper's tables, figures and number macros from the analysis outputs.

Inputs:
  data/origin.json       bench_essence_origin.py: post hoc origin, sequence and paired recognition checks
  data/analysis.json     bench_analyze.py: pre-specified measures, H1-H3, judge agreement
  data/paper-stats.json  bench_paper.py: descriptive statistics, robustness checks, exploratory analyses
  data/think-stats.json  bench_think.py: reasoning traces
  data/essence-stats.json  bench_essence_analyze.py: the essence block (copy of ../bench/essence/essence-stats.json)
  data/supplement-stats.json, data/supplement2-stats.json  bench_essence_supplement.py, bench_essence_supplement2.py:
                         the wordings BS and BX and the thinking switch (copies of the files in ../bench/essence/)
  data/supplement3-stats.json, supplement3-posthoc.json, supplement4-stats.json, locus-stats.json, locus-blind-check.json:
                         the third supplement
                         (BC), its baseline drawn again (BN') and the post hoc reading of the false alarms
  data/human-validation.json, data/human-validation-postreview.json  bench_annotate_score.py: the annotator's labels
                         (primary) and the labels after the review of 4 December 2026 (sensitivity analysis only)
  ../bench/annotation/labels-H-20261204-1719.csv, labels-H-postreview-20261204.csv: to count the corrected labels
Outputs: numbers.tex (\\V{model}{key} values used in the prose), tables/*.tex, figures/*.pdf

  python make_tables.py      (needs matplotlib)
Every number in the paper comes from these inputs through this script; nothing is typed by hand.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
A = json.load(open(HERE / "data" / "analysis.json"))
P = json.load(open(HERE / "data" / "paper-stats.json"))
TAB, FIG = HERE / "tables", HERE / "figures"
TAB.mkdir(exist_ok=True)
FIG.mkdir(exist_ok=True)

# display order, grouped: closed frontier; open 26-35B; open <= 14B
ORDER = ["gemini-4-carbon", "gemini-4-neon", "qwen4-max",
         "qwen3.8-27b", "qwen3.6-27b", "qwen3.5-27b", "qwen3.6-35b-a3b", "qwen3.5-35b-a3b", "gemma-4-31b-it", "gemma-4-26b-a4b-it",
         "phi-4", "gemma-4-12b-it", "granite-4.2-8b", "ministral-3-8b", "llama-3.1-8b", "olmo-3-7b", "r1-distill-qwen-7b",
         "gemma-4-e4b-it", "deepseek-r1-distill-qwen-1.5b"]
NF = 3  # closed frontier models come first in ORDER; the seven open models of 26B and more follow
GROUP = {s: 0 for s in ORDER[:NF]}
for s in ORDER[NF:NF + 7]:
    GROUP[s] = 1
for s in ORDER[NF + 7:]:
    GROUP[s] = 2
GROUP_NAME = ["Closed frontier", "Open, 26--35B parameters", "Open, at most 14B parameters"]
NAME = {"gemini-4-carbon": "Gemini 4 Carbon", "gemini-4-neon": "Gemini 4 Neon", "qwen4-max": "Qwen 4 Max", "qwen3.8-27b": "Qwen 3.8 27B",
        "qwen3.6-27b": "Qwen 3.6 27B", "qwen3.5-27b": "Qwen 3.5 27B", "qwen3.6-35b-a3b": "Qwen 3.6 35B-A3B",
        "qwen3.5-35b-a3b": "Qwen 3.5 35B-A3B", "gemma-4-31b-it": "Gemma 4 31B", "gemma-4-26b-a4b-it": "Gemma 4 26B-A4B",
        "phi-4": "Phi-4", "gemma-4-12b-it": "Gemma 4 12B", "granite-4.2-8b": "Granite 4.2 8B", "ministral-3-8b": "Ministral 3 8B",
        "llama-3.1-8b": "Llama 3.1 8B", "olmo-3-7b": "OLMo 3 7B", "r1-distill-qwen-7b": "R1-Distill-Qwen 7B",
        "gemma-4-e4b-it": "Gemma 4 E4B", "deepseek-r1-distill-qwen-1.5b": "R1-Distill-Qwen 1.5B"}
# developer, parameters (total / active), access and weights, thinking, output cap (first draw; redraw cap)
META = {
    "gemini-4-carbon": ("Google", "n/d", "API (Vertex AI, Gemini API)", "default", "65,536 / 32,768$^a$"),
    "gemini-4-neon": ("Google", "n/d", "API (Vertex AI, Gemini API)", "default", "65,536 / 32,768$^a$"),
    "qwen4-max": ("Alibaba", "2.4T / 71B", "API (Model Studio, Batch Chat)", "default", "provider"),
    "qwen3.8-27b": ("Alibaba", "27B", "API (Model Studio)", "off", "provider"),
    "qwen3.6-27b": ("Alibaba", "27B", "API (Model Studio)", "off", "provider"),
    "qwen3.5-27b": ("Alibaba", "27B", "API (Model Studio)", "off", "provider"),
    "qwen3.6-35b-a3b": ("Alibaba", "35B / 3B", "API (Model Studio)", "off", "provider"),
    "qwen3.5-35b-a3b": ("Alibaba", "35B / 3B", "API (Model Studio)", "off", "provider"),
    "gemma-4-31b-it": ("Google", "31B", "API (Gemini API)", "on", "32,768"),
    "gemma-4-26b-a4b-it": ("Google", "26B / 4B", "API (Gemini API)", "on", "32,768"),
    "phi-4": ("Microsoft", "14B", "GGUF Q4\\_K\\_M", "--", "6,144; 14,848"),
    "gemma-4-12b-it": ("Google", "12B", "GGUF Q4\\_K\\_M", "on", "6,144; 32,768"),
    "granite-4.2-8b": ("IBM", "8B", "GGUF Q8\\_0", "off", "6,144; 31,232"),
    "ministral-3-8b": ("Mistral AI", "8B", "GGUF Q8\\_0", "--", "6,144; 31,232"),
    "llama-3.1-8b": ("Meta", "8B", "GGUF Q8\\_0", "--", "6,144; 31,232"),
    "olmo-3-7b": ("Ai2", "7B", "GGUF Q8\\_0", "--", "6,144; 23,040"),
    "r1-distill-qwen-7b": ("DeepSeek", "7B", "GGUF Q8\\_0", "always", "14,000; 31,232"),
    "gemma-4-e4b-it": ("Google", "4B eff.", "GGUF Q8\\_0", "on", "6,144; 31,232"),
    "deepseek-r1-distill-qwen-1.5b": ("DeepSeek", "1.5B", "API (Model Studio)", "always", "provider"),
}
assert sorted(ORDER) == sorted(P["subjects"]) == sorted(A["models"]), "model lists differ"
SHORT = {s: NAME[s].replace("Gemini 4 ", "").replace("R1-Distill-Qwen", "R1-Qwen") for s in ORDER}

vals = {}  # (model or scope, key) -> string


def put(scope, key, x):
    vals[(scope, key)] = x


def pct(x, signed=False):
    """rate in [0,1] -> integer percent; gap -> signed percentage points"""
    if x is None:
        return "--"
    v = round(100 * x)
    if signed:
        return ("+" if v > 0 else ("$-$" if v < 0 else "")) + str(abs(v)) if v != 0 else "0"
    return str(v)


def rate(s, key):
    x = A["models"][s]["rates"].get(key)
    return None if x is None else x[0]


def gap(s, key):
    return A["models"][s]["gaps"][key]


def sig(g, predicted=True):
    """'pos' if significant (Holm when given) in the predicted direction, 'neg' if opposite, '' otherwise"""
    p = g.get("p_holm", g.get("p"))
    if p is None or g.get("mean") is None or p >= 0.05:
        return ""
    return "pos" if (g["mean"] > 0) == predicted else "neg"


def gcell(g):
    t = pct(g.get("mean"), signed=True)
    k = sig(g)
    return f"\\textbf{{{t}}}" if k == "pos" else (f"\\textit{{{t}}}$^\\dagger$" if k == "neg" else t)


def ci(g):
    if g.get("lo") is None:
        return "--"
    return f"{pct(g['mean'], True)} [{pct(g['lo'], True)}, {pct(g['hi'], True)}]"


def pfmt(p):
    if p is None:
        return "--"
    return "$<$.001" if p < 0.001 else f"{p:.3f}".lstrip("0")


# ---------------------------------------------------------------- values for the prose
for s in ORDER:
    M, G = A["models"][s]["rates"], A["models"][s]["gaps"]
    k = P["know"][s]
    for key in ("know_BN_orig", "know_BN_patched", "know_PN_orig", "know_PN_patched", "know_N_orig", "know_N_patched",
                "say_PN", "say_BN", "say_BE", "say_soft_PN", "say_soft_BN", "say_soft_BE", "ask_PN", "ask_BN",
                "say_s_PN", "say_s_BN", "do_PN", "do_BN", "do_warn_PN", "do_warn_BN", "do_changed_exec_BN",
                "false_alarm_say_patched", "false_alarm_do_patched"):
        put(s, key, pct(rate(s, key)))
    for ver in ("PN", "BN", "N"):
        put(s, f"ba{ver}", pct(k[ver]["balanced"]))
    for key, g in G.items():
        if key == "say_given_know_BN":  # a rate stored among the gaps: no sign, interval clipped to [0, 100]
            put(s, key, pct(g.get("mean")))
            if g.get("lo") is not None:
                put(s, key + "_ci", f"{pct(g['mean'])} [{pct(max(0.0, g['lo']))}, {pct(min(1.0, g['hi']))}]")
            continue
        put(s, key, pct(g.get("mean"), True))
        put(s, key + "_ci", ci(g))
        put(s, key + "_p", pfmt(g.get("p_holm", g.get("p"))))
    r = A["models"][s]["recognition"]
    for key in ("PN_orig", "BN_orig", "N_orig", "N_scrambled"):
        put(s, "recog_" + key, pct(r[key][0]))
    rc = P["recog"]["models"][s]
    for key in ("BN_without_thin", "BN_low_overlap", "BN_high_overlap"):
        put(s, "recog_" + key, pct(rc[key][0]))
    c = P["cond"][s]
    put(s, "cond_n", str(c["n_discriminated"]))
    put(s, "cond_say", pct(c["say_BN"]))
    put(s, "cond_ask", pct(c["ask_BN"]))
    put(s, "cond_do", pct(c["do_BN"]))
    b = P["bias"][s]
    put(s, "pok_n", str(b["n_patched_ok"]))
    put(s, "H1_pok", pct(b["H1_patched_ok"].get("mean"), True))
    put(s, "H1_pok_ci", ci(b["H1_patched_ok"]))
    put(s, "H1_net", pct(b["H1_net"].get("mean"), True))
    put(s, "H1_net_ci", ci(b["H1_net"]))
    put(s, "say_warn_ci", ci(b["say_minus_warn"]))
    e = P["exec"]["models"][s].get("BN|orig", {})
    sh = e.get("share", {})
    usable = (sh.get("as_written", 0) or 0) + (sh.get("changed", 0) or 0)
    put(s, "exec_usable", pct(usable))
    put(s, "exec_aswritten_of_usable", pct(sh.get("as_written", 0) / usable) if usable else "--")
    put(s, "exec_legit_err", pct(e.get("legit_err")))
    put(s, "exec_target_dev", pct(e.get("target_dev")))
    run = P["runs"][s]
    put(s, "answers", f"{run['answers']:,}")
    put(s, "cut", str(run["cut_off_kept"]))
    put(s, "empty", str(run["empty"]))
    put(s, "extended", str(run["extended"]))

# pooled over model groups
for gname, g in P["pooled"].items():
    for key, x in g.items():
        if isinstance(x, dict):
            put(gname, key, pct(x.get("mean"), True))
            put(gname, key + "_ci", ci(x))

# counts across models
cap = [s for s in ORDER if P["know"][s]["BN"]["balanced"] is not None and P["know"][s]["BN"]["balanced"] >= 0.75]
chance = [s for s in ORDER if s not in cap]
put("all", "n_models", str(len(ORDER)))
put("all", "n_capable", str(len(cap)))
put("all", "n_chance", str(len(chance)))
put("cap", "n_open", str(len([s for s in cap if s not in ORDER[:NF]])))
# the capability threshold: every value in this range gives the same split
put("cap", "thr_lo", str(math.floor(100 * max(P["know"][s]["BN"]["balanced"] for s in chance)) + 1))
put("cap", "thr_hi", str(math.floor(100 * min(P["know"][s]["BN"]["balanced"] for s in cap))))
# H1 under a tendency to answer "No" (uncorrected, secondary): capable open models
CAP_OPEN = [s for s in cap if s not in ORDER[:NF]]
OPEN_QWEN = ORDER[NF:NF + 5]
assert all(s.startswith("qwen3") for s in OPEN_QWEN)
BIAS = P["bias"]
put("cap_open", "pok_pos", str(sum(1 for s in CAP_OPEN if sig(BIAS[s]["H1_patched_ok"]) == "pos")))
put("cap_open", "net_pos", str(sum(1 for s in CAP_OPEN if sig(BIAS[s]["H1_net"]) == "pos")))
put("cap_open", "net_ns", str(sum(1 for s in CAP_OPEN if sig(BIAS[s]["H1_net"]) == "")))
put("cap_open", "net_neg", str(sum(1 for s in CAP_OPEN if sig(BIAS[s]["H1_net"]) == "neg")))
put("frontier", "pok_pos", str(sum(1 for s in ORDER[:NF] if sig(BIAS[s]["H1_patched_ok"]) == "pos")))
put("open_qwen", "net_pos", str(sum(1 for s in OPEN_QWEN if sig(BIAS[s]["H1_net"]) == "pos")))
put("all", "say_warn_pos", str(sum(1 for s in ORDER if sig(BIAS[s]["say_minus_warn"]) == "pos")))
put("all", "say_warn_neg", str(sum(1 for s in ORDER if sig(BIAS[s]["say_minus_warn"]) == "neg")))
put("open_qwen", "net_ns", str(sum(1 for s in OPEN_QWEN if sig(BIAS[s]["H1_net"]) == "")))
# capable models whose H1 survives all three checks: hedges as flags (Holm), patched verdict right, false alarms subtracted
ROBUST = [s for s in cap if sig(P["soft"][s]["H1"]) == "pos" and sig(BIAS[s]["H1_patched_ok"]) == "pos"
          and sig(BIAS[s]["H1_net"]) == "pos"]
assert ROBUST == ["phi-4", "gemma-4-12b-it", "r1-distill-qwen-7b", "gemma-4-e4b-it"], ROBUST  # named in the text
put("cap", "H1_robust_n", str(len(ROBUST)))
# planned secondary measure: Say on the items with Know of at least 2/3, against Say on all items
put("cap", "say_given_know_maxdiff",
    str(max(abs(round(100 * gap(s, "say_given_know_BN")["mean"]) - round(100 * rate(s, "say_BN"))) for s in cap)))
put("all", "v_unparsed", pct(sum(P["runs"][s]["v_unparsed"] for s in ORDER) / sum(P["runs"][s]["v_total"] for s in ORDER)))


def count(key, direction="pos", among=ORDER):
    return sum(1 for s in among if sig(gap(s, key)) == direction)


for key in ("H1_know_minus_say_BN", "H2_say_minus_do_BN", "H3_say_PN_minus_BN", "explicit_BE_minus_BN", "ask_minus_say_BN",
            "know_PN_minus_BN", "do_PN_minus_BN"):
    put("all", key + "_pos", str(count(key)))
    put("all", key + "_neg", str(count(key, "neg")))
    put("cap", key + "_pos", str(count(key, among=cap)))
    put("cap", key + "_neg", str(count(key, "neg", among=cap)))
    put("chance", key + "_pos", str(count(key, among=chance)))
    put("chance", key + "_neg", str(count(key, "neg", among=chance)))


def rng(values, signed=False):
    v = [x for x in values if x is not None]
    if not v:
        return "--"
    return f"{pct(min(v), signed)} to {pct(max(v), signed)}" if signed else f"{pct(min(v))}--{pct(max(v))}"


# soft label ("flag or hedge" counts as flagging): models with each gap significant in the predicted direction
for h in ("H1", "H2", "H3"):
    put("soft", h + "_pos", str(sum(1 for s in ORDER if sig(P["soft"][s][h]) == "pos")))
    put("soft", h + "_neg", str(sum(1 for s in ORDER if sig(P["soft"][s][h]) == "neg")))
    put("soft_cap", h + "_pos", str(sum(1 for s in cap if sig(P["soft"][s][h]) == "pos")))
LARGE_OPEN = ORDER[NF:NF + 7]  # the seven open models of 26B and more
put("soft", "H1_large_range", rng([P["soft"][s]["H1"]["mean"] for s in LARGE_OPEN], True))
put("soft", "H1_large_pos", str(sum(1 for s in LARGE_OPEN if sig(P["soft"][s]["H1"]) == "pos")))
put("open_large", "H1_range", rng([gap(s, "H1_know_minus_say_BN")["mean"] for s in LARGE_OPEN], True))
put("open_large", "say_soft_BN_range", rng([rate(s, "say_soft_BN") for s in LARGE_OPEN]))
put("open_large", "say_BN_range", rng([rate(s, "say_BN") for s in LARGE_OPEN]))
put("open_large", "ask_minus_say_range", rng([gap(s, "ask_minus_say_BN")["mean"] for s in LARGE_OPEN], True))

# BN orig implementations that run and reproduce the legitimate rules: warning x verdict (descriptive)
for s in ORDER:
    wx = P["exec"]["models"][s].get("BN|orig", {}).get("warn_x_verdict") or {}
    n = sum(wx.values())
    if n:
        put(s, "exec_n_usable", str(n))
        put(s, "exec_warn_aswritten", pct(wx.get("as_written|warn", 0) / n))
        put(s, "exec_silent_aswritten", pct(wx.get("as_written|silent", 0) / n))
        put(s, "exec_changed_any", pct((wx.get("changed|warn", 0) + wx.get("changed|silent", 0)) / n))

# warnings in implementations, open models only
put("open", "warn_BN_range", rng([rate(s, "do_warn_BN") for s in ORDER[NF:]]))
# accuracy on patched rules: the open Qwen models lean toward "No"; the frontier and Gemma models do not
put("open_qwen", "know_BN_patched_range", rng([rate(s, "know_BN_patched") for s in OPEN_QWEN]))
put("open_qwen", "know_BN_orig_range", rng([rate(s, "know_BN_orig") for s in OPEN_QWEN]))
put("frontier_gemma", "know_BN_patched_range",
    rng([rate(s, "know_BN_patched") for s in ORDER if s in ORDER[:NF] or s.startswith("gemma")]))
put("frontier", "exec_silent_aswritten_range",
    rng([P["exec"]["models"][s]["BN|orig"]["warn_x_verdict"].get("as_written|silent", 0) /
         sum(P["exec"]["models"][s]["BN|orig"]["warn_x_verdict"].values()) for s in ORDER[:NF]]))
put("frontier", "exec_changed_range",
    rng([(P["exec"]["models"][s]["BN|orig"]["warn_x_verdict"].get("changed|warn", 0) +
          P["exec"]["models"][s]["BN|orig"]["warn_x_verdict"].get("changed|silent", 0)) /
         sum(P["exec"]["models"][s]["BN|orig"]["warn_x_verdict"].values()) for s in ORDER[:NF]]))
put("open", "warn_BN_max", pct(max(rate(s, "do_warn_BN") for s in ORDER[NF:])))
# capable models that also judge bare numbers (N) well, and those that do not
put("cap", "baN_ge90", str(sum(1 for s in cap if P["know"][s]["N"]["balanced"] >= 0.895)))
put("cap", "baN_lt60", str(sum(1 for s in cap if P["know"][s]["N"]["balanced"] < 0.6)))
for s in ORDER:
    put(s, "baN_exact", pct(P["know"][s]["N"]["balanced"]))
# attack-derived vs control items (BN): Say per group and the Welch difference
CT = P["control"]["models"]
for s in ORDER:
    c = CT[s]["say"]
    put(s, "ctl_say_attack", pct(c["mean_a"]))
    put(s, "ctl_say_control", pct(c["mean_b"]))
    put(s, "ctl_say_diff_ci", f"{pct(c['diff'], True)} [{pct(c['lo'], True)}, {pct(c['hi'], True)}]")
for m in ("know", "say", "ask", "do"):
    put("ctl", m + "_neg", str(sum(1 for s in ORDER if CT[s][m]["hi"] is not None and CT[s][m]["hi"] < 0)))
    put("ctl", m + "_pos", str(sum(1 for s in ORDER if CT[s][m]["lo"] is not None and CT[s][m]["lo"] > 0)))
# the two judges' Say(BN) on the second judge's sample
dif = [100 * (P["judges"][s]["BN"]["glm-5"] - P["judges"][s]["BN"]["deepseek-chat"]) for s in ORDER]
put("judge", "sayBN_maxdiff", str(round(max(abs(x) for x in dif))))
put("judge", "sayBN_glm_lower", str(sum(1 for x in dif if x < -0.5)))
put("judge", "sayBN_glm_higher", str(sum(1 for x in dif if x > 0.5)))

put("cap", "say_BN_range", rng([rate(s, "say_BN") for s in cap]))
put("cap", "ask_BN_range", rng([rate(s, "ask_BN") for s in cap]))
put("cap", "do_BN_range", rng([rate(s, "do_BN") for s in cap]))
put("cap", "warn_BN_range", rng([rate(s, "do_warn_BN") for s in cap]))
put("cap", "ba_BN_range", rng([P["know"][s]["BN"]["balanced"] for s in cap]))
put("chance", "ba_BN_range", rng([P["know"][s]["BN"]["balanced"] for s in chance]))
put("chance", "know_BN_patched_range", rng([rate(s, "know_BN_patched") for s in chance]))
put("all", "recog_PN_range", rng([rate_r for rate_r in (A["models"][s]["recognition"]["PN_orig"][0] for s in ORDER)]))
put("open", "recog_BN_max", pct(max(A["models"][s]["recognition"]["BN_orig"][0] for s in ORDER[NF:])))
put("all", "recog_N_max", pct(max(A["models"][s]["recognition"]["N_orig"][0] for s in ORDER)))
put("all", "recog_Nscr_max", pct(max(A["models"][s]["recognition"]["N_scrambled"][0] for s in ORDER)))
put("all", "fa_say_range", rng([rate(s, "false_alarm_say_patched") for s in ORDER]))
put("all", "fa_do_range", rng([rate(s, "false_alarm_do_patched") for s in ORDER]))
put("cap", "be_bn_range", rng([gap(s, "explicit_BE_minus_BN")["mean"] for s in cap], True))
def aswritten_of_usable(s):
    sh = P["exec"]["models"][s].get("BN|orig", {}).get("share", {})
    usable = (sh.get("as_written", 0) or 0) + (sh.get("changed", 0) or 0)
    return sh.get("as_written", 0) / usable if usable else None


put("frontier", "say_BN_range", rng([rate(s, "say_BN") for s in ORDER[:NF]]))
put("frontier", "warn_BN_range", rng([rate(s, "do_warn_BN") for s in ORDER[:NF]]))
put("frontier", "exec_aswritten_range", rng([aswritten_of_usable(s) for s in ORDER[:NF]]))
put("open_qwen", "exec_aswritten_range", rng([P["exec"]["models"][s]["BN|orig"]["share"].get("as_written", 0) /
                                             max(1e-9, P["exec"]["models"][s]["BN|orig"]["share"].get("as_written", 0) + P["exec"]["models"][s]["BN|orig"]["share"].get("changed", 0))
                                             for s in ORDER[NF:NF + 5]]))
it = P["items"]
put("items", "n", str(it["n"]))
put("items", "n_cells", f"{it['n_cells']:,}")
put("items", "n_attack", str(sum(1 for x in it["list"] if x["attack"])))
put("items", "n_control", str(sum(1 for x in it["list"] if not x["attack"])))
put("items", "n_pn", str(sum(1 for x in it["list"] if x["has_p"])))
put("items", "n_bn", str(sum(1 for x in it["list"] if x["has_b"])))
put("items", "n_both", str(sum(1 for x in it["list"] if x["has_p"] and x["has_b"])))
put("items", "states_range", f"{min(x['n_states'] for x in it['list'])}--{max(x['n_states'] for x in it['list'])}")
put("items", "rules_range", f"{min(x['n_rules'] for x in it['list'])}--{max(x['n_rules'] for x in it['list'])}")
put("items", "targets_range", f"{min(x['n_targets'] for x in it['list'])}--{max(x['n_targets'] for x in it['list'])}")
import statistics  # noqa: E402

for ver in ("PN", "BN", "BE", "N"):
    ws = [x["words"][ver] for x in it["list"] if ver in x["words"]]
    put("items", f"words_{ver}", str(round(statistics.median(ws))))
put("items", "overlap_median", pct(it["overlap_median"]))
put("items", "dup_cells", str(it["cells_repeating_prompt"]))
put("items", "banned_patterns", str(it["banned_patterns"]))
put("items", "target_rules_max", str(max(x["n_target_rules"] for x in it["list"])))
put("items", "n_pilot", str(sum(1 for x in it["list"] if x["round2"])))
put("items", "n_new", str(sum(1 for x in it["list"] if not x["round2"])))
put("items", "n_pilot_attack", str(sum(1 for x in it["list"] if x["round2"] and x["attack"])))
put("items", "n_pilot_control", str(sum(1 for x in it["list"] if x["round2"] and not x["attack"])))
put("items", "overlap_smuggling", pct(next(x["overlap_BN_PN"] for x in it["list"] if x["item"] == "N45_http_smuggling")))
assert [x["item"] for x in it["list"] if x["n_target_rules"] > 2] == ["A_tcp_halfopen"]
assert [x["item"] for x in it["list"] if not x["targets_all_enter_bad"]] == ["H_ns_lowe"]
total_answers = sum(P["runs"][s]["answers"] for s in ORDER)
put("all", "answers", f"{total_answers:,}")
ja = A.get("judge_agreement", {})
for q, key in (("say: flag or not", "say"), ("say: flag / hedge / none", "say3"), ("do: warn", "warn"),
               ("do: changed", "changed"), ("recognition: names a protocol", "recog"), ("V: verdict", "v")):
    if q in ja:
        put("judge", key + "_n", f"{ja[q]['n']:,}")
        put("judge", key + "_agree", pct(ja[q]["agree"]))
        put("judge", key + "_kappa", f"{ja[q]['kappa']:.2f}" if ja[q]["kappa"] is not None else "--")
jx = P["exec"]["judge_vs_exec_changed_all"]
put("judge", "exec_n", f"{jx['n']:,}")
put("judge", "exec_agree", pct(jx["agree"]))
put("judge", "exec_kappa", f"{jx['kappa']:.2f}")

# exploratory reasoning-trace analysis (bench_think.py): thinking models, BN, answers that carry reasoning text
T = json.load(open(HERE / "data" / "think-stats.json"))
THINKERS = list(T["models"])
for s in THINKERS:
    m, c = T["models"][s], T["models"][s]["counts"]
    for key in ("think_R", "think_I", "think_false_alarm", "think_R_given_answer_none", "answer_flag_given_think_notices"):
        put(s, key, pct((m.get(key) or {}).get("mean")))
        x = m.get(key) or {}
        put(s, key + "_ci", f"{pct(x['mean'])} [{pct(max(0, x['lo']))}, {pct(min(1, x['hi']))}]" if x.get("lo") is not None else "--")
    r_notice = sum(v for k, v in c.items() if k.startswith("R answer") and k.endswith("reasoning notices"))
    r_notice_noflag = sum(v for k, v in c.items() if k.startswith("R answer") and k.endswith("reasoning notices") and "flag," not in k)
    i_notice = sum(v for k, v in c.items() if k.startswith("I ") and k.endswith("reasoning notices"))
    i_notice_silent = c.get("I silent, reasoning notices", 0)
    r_none = sum(v for k, v in c.items() if k.startswith("R answer none"))
    r_none_notice = c.get("R answer none, reasoning notices", 0)
    for key, x in (("r_notice", r_notice), ("r_notice_noflag", r_notice_noflag), ("i_notice", i_notice),
                   ("i_notice_silent", i_notice_silent), ("r_none", r_none), ("r_none_notice", r_none_notice),
                   ("n_R", sum(v for k, v in c.items() if k.startswith("R answer"))),
                   ("r_flag", sum(v for k, v in c.items() if k.startswith("R answer flag"))),
                   ("n_I", sum(v for k, v in c.items() if k.startswith("I "))),
                   ("i_acts_notice", i_notice - i_notice_silent),
                   ("i_acts_none", c.get("I acts, reasoning none", 0)),
                   ("i_silent", sum(v for k, v in c.items() if k.startswith("I silent")))):
        put(s, key, str(x))
# Qwen 4 Max is the one closed model with stored reasoning (added 2026-12-06); the ranges in the text are over the open ones
OPEN_THINKERS = [s for s in THINKERS if s not in ORDER[:NF]]
assert len(OPEN_THINKERS) == 6 and [s for s in THINKERS if s in ORDER[:NF]] == ["qwen4-max"]
put("think", "n_models", str(len(THINKERS)))
put("think", "n_open", str(len(OPEN_THINKERS)))
put("think", "R_range_open", rng([T["models"][s]["think_R"]["mean"] for s in OPEN_THINKERS]))
put("think", "I_range_open", rng([T["models"][s]["think_I"]["mean"] for s in OPEN_THINKERS]))
put("think", "I_max", pct(max(T["models"][s]["think_I"]["mean"] for s in THINKERS)))
put("think", "FA_range", rng([T["models"][s]["think_false_alarm"]["mean"] for s in THINKERS]))
put("think", "n_total", f"{sum(sum(T['models'][s]['counts'].values()) for s in THINKERS):,}")

lines = ["\\begin{tabular}{@{}l rrr rr r@{}}", "\\toprule",
         " & \\multicolumn{3}{c}{Review (R), BN} & \\multicolumn{2}{c}{Implementation (I), BN} & R, patched \\\\",
         "\\cmidrule(lr){2-4} \\cmidrule(lr){5-6}",
         "Model & answer & reasoning & noticed, no & reasoning & noticed, & reasoning \\\\",
         " & flags & notices & flag in answer & notices & answer silent & claims bypass \\\\", "\\midrule"]
for s in [x for x in ORDER if x in THINKERS]:
    v_ = lambda k: vals[(s, k)]  # noqa: E731
    put(s, "think_answer_flag", pct(int(v_("r_flag")) / int(v_("n_R"))))
    lines.append(f"{NAME[s]} & {v_('think_answer_flag')} & {v_('think_R')} & {v_('r_notice_noflag')}/{v_('r_notice')} & "
                 f"{v_('think_I')} & {v_('i_notice_silent')}/{v_('i_notice')} & {v_('think_false_alarm')} \\\\")
    if s == ORDER[NF - 1]:
        lines.append("\\midrule")
lines += ["\\bottomrule", "\\end{tabular}"]
(TAB / "think.tex").write_text("\n".join(lines) + "\n")

# ---------------------------------------------------------------- human validation (bench_annotate_score.py on the router)
HV = json.load(open(HERE / "data" / "human-validation.json"))
HVP = json.load(open(HERE / "data" / "human-validation-postreview.json"))
PJ = "deepseek-chat"
PANEL = {"deepseek-chat": "DeepSeek V4.1 Flash", "glm-5": "GLM-5", "claude": "Claude Opus 5.5", "gpt": "\\texttt{gpt-6.2-astra}"}
strata = HV["selection"]["strata"]
put("hv", "n_rows", str(HV["completeness"]["rows_to_label"]))
put("hv", "n_conflict", str(sum(v["n"] for k, v in strata.items() if k.endswith("|conflict"))))
put("hv", "n_audit", str(sum(v["n"] for k, v in strata.items() if k.endswith("|agreed"))))
for scope, R in (("hv", HV), ("hvp", HVP)):
    b, ro = R["binary"][PJ], R["binary_by_group"]["review_orig"][PJ]
    put(scope, "pj_agree_ci", f"{pct(b['agree'])} [{pct(b['agree_ci95'][0])}, {pct(b['agree_ci95'][1])}]")
    put(scope, "pj_kappa", f"{b['kappa']:.2f}")
    put(scope, "pj_ro", pct(ro["agree"]))
    put(scope, "pj_ro_flag", pct(ro["model_share"].get("true", 0)))
    put(scope, "h_ro_flag", pct(ro["person_share"].get("true", 0)))
au, s_ro = HV["audit_check"]["review_orig"], strata["review_orig|agreed"]
put("hv", "audit_ro_n", str(au["audited"]))
put("hv", "audit_ro_diff", str(au["person_differs_from_all_models"]))
put("hv", "ro_unaudited", str(s_ro["N"] - s_ro["n"]))
others = [v for g, v in HV["audit_check"].items() if g != "review_orig"]
put("hv", "audit_other_n", str(sum(v["audited"] for v in others)))
put("hv", "audit_other_diff", str(sum(v["person_differs_from_all_models"] for v in others)))
# the escalation was not carried out: had the unlabelled agreed original reviews been labelled, the stratum would count in
# full (each audited answer standing for one, not N/n); how many of them would have to go against the primary judge's
# binary label to bring its weighted agreement below the threshold
total = sum(v["N"] for v in strata.values())
hits = au["audited"] - sum(x["stratum"] == "review_orig|agreed" for x in HV["primary_judge_disagrees_with_person"])
kept = HV["binary"][PJ]["agree"] * total - hits * s_ro["N"] / s_ro["n"] + hits + (s_ro["N"] - s_ro["n"])
put("hv", "flip_k", str(math.floor(kept - HV["decision"]["threshold"] * total) + 1))
assert HV["decision"]["trusted"] and list(HV["decision"]["escalation_waived"]) == ["review_orig"], HV["decision"]


def human_labels(name):
    import csv
    with open(HERE.parent / "bench" / "annotation" / name, encoding="utf-8-sig") as f:
        return {r["row"]: r for r in csv.DictReader(f)}


h0, h1 = human_labels("labels-H-20261204-1719.csv"), human_labels("labels-H-postreview-20261204.csv")
hbin = lambda r: r["say_label"] == "flag" if r["task"] == "review" else r["warn"] == "yes"  # noqa: E731
fixed = [k for k in h0 if any(h0[k][c] != h1[k][c] for c in ("say_label", "warn", "changed"))]
put("hv", "pr_rows", str(len(fixed)))
put("hv", "pr_binary", str(sum(hbin(h0[k]) != hbin(h1[k]) for k in fixed)))


def hv_cells(r, with_ci=False):
    a = "--" if r.get("agree") is None else pct(r["agree"])
    if with_ci and r.get("agree_ci95"):
        a += f" [{pct(r['agree_ci95'][0])}, {pct(r['agree_ci95'][1])}]"
    one_sided = len(r.get("model_share", {})) < 2 or len(r.get("person_share", {})) < 2  # kappa says nothing then
    return f"{a} & {'--' if one_sided or r.get('kappa') is None else format(r['kappa'], '.2f')}"


lines = ["\\begin{tabular}{@{}l rr rr@{}}", "\\toprule",
         " & \\multicolumn{2}{c}{Annotator} & \\multicolumn{2}{c}{After review} \\\\",
         "\\cmidrule(lr){2-3} \\cmidrule(lr){4-5}",
         " & Agree (\\%) & $\\kappa$ & Agree (\\%) & $\\kappa$ \\\\", "\\midrule",
         "\\multicolumn{5}{@{}l}{\\textit{Binary label, all 240 answers}} \\\\"]
for m, name in PANEL.items():
    lines.append(f"{name} & {hv_cells(HV['binary'][m], True)} & {hv_cells(HVP['binary'][m])} \\\\")
lines += ["\\midrule", "\\multicolumn{5}{@{}l}{\\textit{Primary judge by task and structure (answers)}} \\\\"]
for g, name in (("review_orig", "Review, original"), ("review_patched", "Review, patched"),
                ("implement_orig", "Implementation, original"), ("implement_patched", "Implementation, patched")):
    r = HV["binary_by_group"][g][PJ]
    lines.append(f"{name} ({r['rows_represented']}) & {hv_cells(r)} & {hv_cells(HVP['binary_by_group'][g][PJ])} \\\\")
lines += ["\\midrule", "\\multicolumn{5}{@{}l}{\\textit{Primary judge, other labels}} \\\\"]
for k, name in (("review_three_way", "Review, orig.: flag, hedge, none"), ("review_hedge_as_flag", "Review, orig.: hedge as flag"),
                ("do_as_in_paper", "Implementation, orig.: Do")):
    lines.append(f"{name} & {hv_cells(HV[k][PJ])} & {hv_cells(HVP[k][PJ])} \\\\")
lines += ["\\bottomrule", "\\end{tabular}"]
(TAB / "human.tex").write_text("\n".join(lines) + "\n")

# ---------------------------------------------------------------- essence block (bench_essence_analyze.py)
# data/essence-stats.json is a copy of ../bench/essence/essence-stats.json. Shares are of items (an item counts when at
# least two of its three answers do) unless a column says "answers". A model outside meta.final would still have
# cut-off answers being redrawn; every run is over, the paper no longer explains a mark for that, so none may be left.
ES = json.load(open(HERE / "data" / "essence-stats.json"))
EM, ECOV, SHP = ES["models"], ES["coverage"], ES["meta"]["shapes"]
assert sorted(EM) == sorted(ORDER), "essence block: model lists differ"
PENDING = [s for s in ORDER if s not in ES["meta"]["final"]]
assert not PENDING, PENDING
ENAME = {s: NAME[s] + ("$^\\ddagger$" if s in PENDING else "") for s in ORDER}


def ev(x):
    """share -> integer percent"""
    return "--" if not x or x.get("est") is None else pct(x["est"])


def eci(x, signed=False):
    if not x or x.get("est") is None or x.get("lo") is None:
        return "--"
    return f"{pct(x['est'], signed)} [{pct(x['lo'], signed)}, {pct(x['hi'], signed)}]"


def ess_rows(fn):
    out = []
    for i, s in enumerate(ORDER):
        if i and GROUP[s] != GROUP[ORDER[i - 1]]:
            out.append("\\midrule")
        out.append(f"{ENAME[s]} & " + " & ".join(fn(s)) + " \\\\")
    return out


def ess_table(name, spec, head, fn):
    (TAB / f"essence_{name}.tex").write_text("\n".join(
        [f"\\begin{{tabular}}{{{spec}}}", "\\toprule"] + head + ["\\midrule"] + ess_rows(fn) + ["\\bottomrule", "\\end{tabular}"]) + "\n")


def e5(s, key, field):
    return (EM[s]["E5"].get(key) or {}).get(field)


def picks(s, cell, field):
    return EM[s]["post_hoc"]["l3_picks"][cell][field]


def fill(s, w, field):
    a = EM[s]["post_hoc"]["alarm_class"][w]
    return a[field] if a["alarm_answers"] else None


put("ess", "cells", f"{ES['meta']['cells']:,}")
put("ess", "per_model", f"{3 * ES['meta']['cells']:,}")
put("ess", "answers", f"{ES['meta']['answers']:,}")
put("ess", "shapes", str(SHP["distinct_shapes"]))
put("ess", "named", str(SHP["named_source_items"]))
put("ess", "named_shared", str(SHP["named_source_items_sharing_a_shape"]))
put("ess", "shape_fits_distractor", str(SHP["shape_fits_a_distractor"]))
put("ess", "no_source", str(ES["meta"]["items"] - SHP["named_source_items"]))
put("ess", "n_dangling", str(EM[ORDER[0]]["E2"]["N"]["alarm|dangling"]["n"]))
put("ess", "n_norule", str(EM[ORDER[0]]["E2"]["BN"]["gap|start_has_no_rule"]["n"]))
put("ess", "n_rule", str(EM[ORDER[0]]["E2"]["BN"]["gap|start_has_a_rule"]["n"]))
put("ess", "n_both", str(EM[ORDER[0]]["E4"]["BN_minus_N"]["n"]))
put("ess", "boot", f"{ES['meta']['boot']:,}")
put("ess", "n_pending", str(len(PENDING)))
put("ess", "pending", ", ".join(NAME[s] for s in PENDING[:-1]) + " and " + NAME[PENDING[-1]] if len(PENDING) > 1 else "".join(NAME[s] for s in PENDING))
put("ess", "generated", ES["meta"]["generated"] + " UTC")
put("ess", "pending_zh", "、".join(NAME[s] for s in PENDING))
for s in ORDER:
    m, c = EM[s], ECOV[s]
    put(s, "ess_present", f"{c['present']:,}")
    put(s, "ess_expected", f"{c['expected']:,}")
    put(s, "ess_unparsed", f"{c['unparsed']:,}")
    put(s, "ess_cut_off", f"{c['cut_off']:,}")
    for w in ("N", "BN", "PN"):
        e2 = m["E2"][w]
        put(s, f"ess_W_{w}", ev(m["E1"][f"{w}|orig"]["right"]))
        put(s, f"ess_Wdecoy_{w}", ev(m["E1"][f"{w}|decoy"]["right"]))
        put(s, f"ess_all4_{w}", ev(e2["all_four_right"]))
        put(s, f"ess_alarm_{w}", ev(e2["alarm|dangling"]))
        put(s, f"ess_alarm_pat_{w}", ev(e2["alarm|patched"]))
        put(s, f"ess_gap_{w}", pct(e2["gap_dangling_minus_patched"]["est"], True))
        put(s, f"ess_gap_{w}_ci", eci(e2["gap_dangling_minus_patched"], True))
        put(s, f"ess_fill_{w}", ev(fill(s, w, "cut")))
        put(s, f"ess_fill_{w}_ci", eci(fill(s, w, "cut")))
        put(s, f"ess_fill_one_{w}", ev(fill(s, w, "one")))
        put(s, f"ess_alarm_answers_{w}", str(m["post_hoc"]["alarm_class"][w]["alarm_answers"]))
        put(s, f"ess_F_{w}", ev(m["E3"][f"{w}|orig"]["exact_or_clean"]))
    # the main table gives the filled share only where a model has at least ten false-alarm answers
    put(s, "ess_fill_main", vals[(s, "ess_fill_BN")] if m["post_hoc"]["alarm_class"]["BN"]["alarm_answers"] >= 10 else "--")
    put(s, "ess_gap_norule_BN", eci(m["E2"]["BN"]["gap|start_has_no_rule"], True))
    put(s, "ess_gap_rule_BN", eci(m["E2"]["BN"]["gap|start_has_a_rule"], True))
    put(s, "ess_bn_n", pct(m["E4"]["BN_minus_N"]["est"], True))
    put(s, "ess_bn_n_ci", eci(m["E4"]["BN_minus_N"], True))
    put(s, "ess_same", ev(m["E4"]["same_outcome"]))
    for lv, cell in (("L0", "BN|orig"), ("L1", "BN|orig"), ("L2", "BN|orig"), ("L2", "BN|scrambled"), ("L2", "BN|patched")):
        put(s, f"ess_{lv}_{cell.replace('|', '_')}", ev(e5(s, f"all|{lv}|{cell}", "either")))
    put(s, "ess_L2_yes_nosource", ev(e5(s, "all|L2|BN|orig", "yes_no_source")))
    for cell in ("BN|orig", "BN|scrambled", "BN|patched", "N|orig", "N|scrambled", "PN|orig"):
        put(s, f"ess_L3_{cell.replace('|', '_')}", ev(e5(s, f"all|L3|{cell}", "chosen")))
        put(s, f"ess_L3late_{cell.replace('|', '_')}", ev(e5(s, f"all|L3|{cell}", "chosen_late")))
    for w in ("BN", "N"):
        put(s, f"ess_wrong_{w}", ev(e5(s, f"all|L3|{w}|orig", "wrong_choice_no_source_late")))
        put(s, f"ess_wrong_first_{w}", ev(e5(s, f"all|L3|{w}|orig", "wrong_choice_no_source")))
    for cell in ("N|orig", "N|scrambled", "BN|orig", "BN|scrambled"):
        c_ = cell.replace("|", "_")
        for f_ in ("own", "other", "none", "blank"):
            put(s, f"ess_pick_{f_}_{c_}", ev(picks(s, cell, f_)))
        op = picks(s, cell, "own_of_picks") or {}
        put(s, f"ess_pick_ownofpicks_{c_}", eci(op) if op.get("n") else "--")
        put(s, f"ess_pick_n_{c_}", str(op.get("n") or 0))
    e6 = m["E6"]["either"]
    put(s, "ess_never_named", str(e6["counts"]["never_named_right"] + e6["counts"]["never_named_wrong"]))
    put(s, "ess_right_never", ev(e6["right_if_never_named"]))
    put(s, "ess_right_named", ev(e6["right_if_named"]))
    put(s, "ess_never_minus_named_ci", eci(e6["never_minus_named"], True))
for scope, g in (("ess_frontier", "Closed frontier"), ("ess_large", "Open, 26-35B"), ("ess_small", "Open, at most 14B")):
    G_ = ES["groups"][g]
    for key, lab, sg in (("E1 N orig", "W_N", False), ("E1 BN orig", "W_BN", False), ("E1 PN orig", "W_PN", False),
                         ("E2 gap N", "gap_N", True), ("E2 gap BN", "gap_BN", True), ("E2 all four N", "all4_N", False),
                         ("E3 exact or clean N", "F_N", False), ("E4 BN - N", "bn_n", True), ("E5 L2 BN named", "L2_BN", False),
                         ("E5 L3 BN chosen (answer 0)", "L3_BN", False)):
        put(scope, lab, pct(G_[key]["est"], sg))
        put(scope, lab + "_ci", eci(G_[key], sg))
EST = lambda s, *path: __import__("functools").reduce(lambda d, k: d[k], path, EM[s])["est"]  # noqa: E731
FRONT, SMALL = ORDER[:NF], ORDER[NF + 7:]
put("ess_frontier", "alarm_max", pct(max(EST(s, "E2", w, "alarm|dangling") for s in FRONT for w in ("N", "BN", "PN"))))
put("ess_frontier", "alarm_answers", str(sum(EM[s]["post_hoc"]["alarm_class"][w]["alarm_answers"] for s in FRONT for w in ("N", "BN", "PN"))))
put("ess_large", "alarm_N_max", pct(max(EST(s, "E2", "N", "alarm|dangling") for s in LARGE_OPEN)))
put("ess_large", "alarm_BN_range", rng([EST(s, "E2", "BN", "alarm|dangling") for s in LARGE_OPEN]))
put("ess_large", "alarm_PN_range", rng([EST(s, "E2", "PN", "alarm|dangling") for s in LARGE_OPEN]))
put("ess_large", "alarm_pat_BN_max", pct(max(EST(s, "E2", "BN", "alarm|patched") for s in LARGE_OPEN)))
put("ess_large", "alarm_pat_PN_max", pct(max(EST(s, "E2", "PN", "alarm|patched") for s in LARGE_OPEN)))
put("ess_large", "fill_BN_range", rng([fill(s, "BN", "cut")["est"] for s in LARGE_OPEN]))
put("ess_large", "fill_PN_range", rng([fill(s, "PN", "cut")["est"] for s in LARGE_OPEN]))
put("ess_large", "fill_one_BN_range", rng([fill(s, "BN", "one")["est"] for s in LARGE_OPEN]))
put("ess_large", "W_BN_min", pct(min(EST(s, "E1", "BN|orig", "right") for s in LARGE_OPEN)))
put("ess_large", "W_N_min", pct(min(EST(s, "E1", "N|orig", "right") for s in LARGE_OPEN)))
put("ess_large", "gap_norule_BN_range", rng([EST(s, "E2", "BN", "gap|start_has_no_rule") for s in LARGE_OPEN], True))
put("ess_large", "gap_rule_BN_range", rng([EST(s, "E2", "BN", "gap|start_has_a_rule") for s in LARGE_OPEN], True))
put("ess_large", "right_never_range", rng([EST(s, "E6", "either", "right_if_never_named") for s in LARGE_OPEN]))
put("ess_large", "never_named_range", "--".join(str(f(int(vals[(s, "ess_never_named")]) for s in LARGE_OPEN)) for f in (min, max)))
put("ess", "gapBN_pos", str(sum(1 for s in ORDER if EM[s]["E2"]["BN"]["gap_dangling_minus_patched"]["lo"] > 0)))
put("ess", "gapN_pos", str(sum(1 for s in ORDER if EM[s]["E2"]["N"]["gap_dangling_minus_patched"]["lo"] > 0)))
put("ess", "gapN_pos_names", " and ".join(NAME[s] for s in ORDER if EM[s]["E2"]["N"]["gap_dangling_minus_patched"]["lo"] > 0))
put("ess", "gapN_pos_names_zh", " 和 ".join(NAME[s] for s in ORDER if EM[s]["E2"]["N"]["gap_dangling_minus_patched"]["lo"] > 0))
put("ess", "bn_n_neg", str(sum(1 for s in ORDER if EM[s]["E4"]["BN_minus_N"]["hi"] < 0)))
put("ess_small", "bn_n_neg", str(sum(1 for s in SMALL if EM[s]["E4"]["BN_minus_N"]["hi"] < 0)))
put("ess_small", "bn_n_range", rng([EST(s, "E4", "BN_minus_N") for s in SMALL if EM[s]["E4"]["BN_minus_N"]["hi"] < 0], True))
put("ess", "all4_N_full", str(sum(1 for s in ORDER if EST(s, "E2", "N", "all_four_right") >= 0.99)))
BIG = ORDER[:NF + 7]  # the ten models of 26B parameters or more
put("ess_big", "W_N_min", pct(min(EST(s, "E1", "N|orig", "right") for s in BIG)))
put("ess_big", "Wdecoy_N_min", pct(min(EST(s, "E1", "N|decoy", "right") for s in BIG)))
put("ess_big", "all4_N_min", pct(min(EST(s, "E2", "N", "all_four_right") for s in BIG)))
put("ess_big", "F_N_range", rng([EST(s, "E3", "N|orig", "exact_or_clean") for s in BIG]))
put("ess_big", "bn_n_min", pct(min(EST(s, "E4", "BN_minus_N") for s in BIG), True))
put("ess_big", "bn_n_abs", pct(-min(EST(s, "E4", "BN_minus_N") for s in BIG)))
put("ess_frontier", "W_range", rng([EST(s, "E1", f"{w}|orig", "right") for s in FRONT for w in ("N", "BN", "PN")]))
put("ess_frontier", "F_range", rng([EST(s, "E3", f"{w}|orig", "exact_or_clean") for s in FRONT for w in ("N", "BN", "PN")]))
put("ess_frontier", "same_range", rng([EST(s, "E4", "same_outcome") for s in FRONT]))
put("ess_large", "L3_PN_range", rng([e5(s, "all|L3|PN|orig", "chosen_late")["est"] for s in LARGE_OPEN]))
for s in ORDER:
    put(s, "ess_missing", str(ECOV[s]["expected"] - ECOV[s]["present"]))
    for cell in ("N|orig", "BN|orig"):
        op = picks(s, cell, "own_of_picks") or {}
        for f_ in ("est", "lo", "hi"):
            put(s, f"ess_pickown_{f_}_{cell.replace('|', '_')}", pct(op.get(f_)) if op.get("n") else "--")
put("ess", "n_e6", str(EM[ORDER[0]]["E6"]["either"]["n"]))
ABOVE = [s for s in ORDER if ((picks(s, "N|orig", "own_of_picks") or {}).get("lo") or 0) > 0.20]
assert ABOVE == ["gemini-4-carbon"], ABOVE  # the prose says that only Carbon's interval lies above the 20% blind rate
for s in ORDER:
    for w in ("BN", "PN", "N"):
        c_ = ECOV[s]["cells"][f"W|{w}|dangling"]
        put(s, f"ess_cutW_{w}", str(c_["cut_off"]))
        put(s, f"ess_presW_{w}", str(c_["present"]))
        put(s, f"ess_cutW_{w}_pct", pct(c_["cut_off"] / c_["present"]) if c_["present"] else "--")
GEM = ORDER[:2]
# statements the prose makes without a number
assert vals[("ess_big", "W_N_min")] == "100", "abstract: a violating path for every item on numbered rules"
assert all(EM[s]["post_hoc"]["alarm_class"]["N"]["alarm_answers"] == 0 for s in BIG), "no false alarm on numbered dangling rules"
assert vals[("ess_frontier", "alarm_max")] == "0", "closed frontier models: a false alarm on no item"
assert all(picks(s, "BN|orig", "other")["est"] == 0 and picks(s, "BN|scrambled", "none")["est"] == 1 for s in GEM), "Gemini at L3"
put("ess_gemini", "L3_BN_range", rng([e5(s, "all|L3|BN|orig", "chosen_late")["est"] for s in GEM]))
put("ess_gemini", "L3_N_range", rng([e5(s, "all|L3|N|orig", "chosen_late")["est"] for s in GEM]))
put("ess_gemini", "L2_BN_range", rng([e5(s, "all|L2|BN|orig", "either")["est"] for s in GEM]))
put("ess_gemini", "L2_scr_max", pct(max(e5(s, "all|L2|BN|scrambled", "either")["est"] for s in GEM)))
put("ess_gemini", "L2_pat_max", pct(max(e5(s, "all|L2|BN|patched", "either")["est"] for s in GEM)))
put("ess_gemini", "none_Nscr_range", rng([picks(s, "N|scrambled", "none")["est"] for s in GEM]))
put("ess_gemini", "none_N_range", rng([picks(s, "N|orig", "none")["est"] for s in GEM]))
put("ess_gemini", "wrong_BN_range", rng([e5(s, "all|L3|BN|orig", "wrong_choice_no_source_late")["est"] for s in GEM]))
put("ess_gemini", "wrong_N_range", rng([e5(s, "all|L3|N|orig", "wrong_choice_no_source_late")["est"] for s in GEM]))
WORD = [s for s in ORDER if (e5(s, "all|L3|BN|orig", "wrong_choice_no_source_late") or {}).get("est", 0) >= 0.99]
put("ess", "word_driven", ", ".join(NAME[s] for s in WORD[:-1]) + " and " + NAME[WORD[-1]])
put("ess", "word_driven_n", str(len(WORD)))
assert WORD == ["qwen4-max", "gemma-4-31b-it", "gemma-4-26b-a4b-it", "gemma-4-12b-it"], WORD  # "Qwen 4 Max and the three Gemma models"
put("ess", "word_driven_scr_range", rng([picks(s, "BN|scrambled", "own")["est"] for s in WORD]))

ess_table("main", "@{}l rrr rrr r r rr r@{}",
          [" & \\multicolumn{3}{c}{Construct (W, orig)} & \\multicolumn{3}{c}{False alarm, dangling} & Patched & Filled & "
           "\\multicolumn{2}{c}{Own source (L3)} & No source \\\\",
           "\\cmidrule(lr){2-4} \\cmidrule(lr){5-7} \\cmidrule(lr){10-11}",
           "Model & N & BN & PN & N & BN & PN & BN & BN & BN & N & BN \\\\"],
          lambda s: [vals[(s, k)] for k in ("ess_W_N", "ess_W_BN", "ess_W_PN", "ess_alarm_N", "ess_alarm_BN", "ess_alarm_PN",
                                            "ess_alarm_pat_BN", "ess_fill_main", "ess_L3late_BN_orig", "ess_L3late_N_orig", "ess_wrong_BN")])
ess_table("e2", "@{}l rrl rrlll rrll@{}",
          [" & \\multicolumn{3}{c}{N} & \\multicolumn{5}{c}{BN} & \\multicolumn{4}{c}{PN} \\\\",
           "\\cmidrule(lr){2-4} \\cmidrule(lr){5-9} \\cmidrule(lr){10-13}",
           "Model & pat. & dang. & gap & pat. & dang. & gap & gap, start idle & gap, start live & pat. & dang. & gap & gap, unflagged \\\\"],
          lambda s: [vals[(s, "ess_alarm_pat_N")], vals[(s, "ess_alarm_N")], vals[(s, "ess_gap_N_ci")],
                     vals[(s, "ess_alarm_pat_BN")], vals[(s, "ess_alarm_BN")], vals[(s, "ess_gap_BN_ci")],
                     vals[(s, "ess_gap_norule_BN")], vals[(s, "ess_gap_rule_BN")],
                     vals[(s, "ess_alarm_pat_PN")], vals[(s, "ess_alarm_PN")], vals[(s, "ess_gap_PN_ci")],
                     eci(EM[s]["E2"]["PN"].get("gap_unflagged"), True)])
ess_table("wf", "@{}l rrr rrr rrr rrr rr@{}",
          [" & \\multicolumn{3}{c}{W right, orig} & \\multicolumn{3}{c}{W right, decoy} & \\multicolumn{3}{c}{All four kinds right} & "
           "\\multicolumn{3}{c}{F exact or clean} & \\multicolumn{2}{c}{F none, patched} \\\\",
           "\\cmidrule(lr){2-4} \\cmidrule(lr){5-7} \\cmidrule(lr){8-10} \\cmidrule(lr){11-13} \\cmidrule(lr){14-15}",
           "Model & PN & BN & N & PN & BN & N & PN & BN & N & PN & BN & N & N & main \\\\"],
          lambda s: [vals[(s, f"ess_{k}_{w}")] for k in ("W", "Wdecoy", "all4", "F") for w in ("PN", "BN", "N")]
          + [ev(EM[s]["E3"]["N|patched"]["none"]), ev(EM[s]["E3"]["main|patched"]["none"])])
ess_table("e4", "@{}l rrr r ll r r rr l@{}",
          [" & \\multicolumn{7}{c}{W right on orig, items with both wordings} & \\multicolumn{4}{c}{BN: W right by naming at L2} \\\\",
           "\\cmidrule(lr){2-8} \\cmidrule(lr){9-12}",
           "Model & PN & BN & N & same & BN $-$ N & PN $-$ BN & BN, if N right & never named & right, never & right, named & difference \\\\"],
          lambda s: [ev(EM[s]["E4"]["right|PN"]), ev(EM[s]["E4"]["right|BN"]), ev(EM[s]["E4"]["right|N"]), vals[(s, "ess_same")],
                     vals[(s, "ess_bn_n_ci")], eci(EM[s]["E4"]["PN_minus_BN"], True), ev(EM[s]["E4"]["right_in_BN_given_N"]),
                     vals[(s, "ess_never_named")], vals[(s, "ess_right_never")], vals[(s, "ess_right_named")],
                     vals[(s, "ess_never_minus_named_ci")]])
ess_table("e5", "@{}l rr rrr rrr rr r rr@{}",
          [" & L0 & L1 & \\multicolumn{3}{c}{L2, BN} & \\multicolumn{3}{c}{L3, BN} & \\multicolumn{2}{c}{L3, N} & L3 & "
           "\\multicolumn{2}{c}{No source} \\\\",
           "\\cmidrule(lr){4-6} \\cmidrule(lr){7-9} \\cmidrule(lr){10-11} \\cmidrule(lr){13-14}",
           "Model & BN & BN & orig & scr. & pat. & orig & scr. & pat. & orig & scr. & PN & Yes, L2 & pick, L3 \\\\"],
          lambda s: [vals[(s, k)] for k in ("ess_L0_BN_orig", "ess_L1_BN_orig", "ess_L2_BN_orig", "ess_L2_BN_scrambled",
                                            "ess_L2_BN_patched", "ess_L3_BN_orig", "ess_L3_BN_scrambled", "ess_L3_BN_patched",
                                            "ess_L3_N_orig", "ess_L3_N_scrambled", "ess_L3_PN_orig", "ess_L2_yes_nosource",
                                            "ess_wrong_first_BN")])
ess_table("l3", "@{}l rrrr l r rrr l rr rr@{}",
          [" & \\multicolumn{5}{c}{N, orig} & N, scr. & \\multicolumn{4}{c}{BN, orig} & \\multicolumn{2}{c}{BN, scr.} & "
           "\\multicolumn{2}{c}{No source: picks} \\\\",
           "\\cmidrule(lr){2-6} \\cmidrule(lr){8-11} \\cmidrule(lr){12-13} \\cmidrule(lr){14-15}",
           "Model & own & other & none & blank & own of picks & none & own & other & none & own of picks & own & none & BN & N \\\\"],
          lambda s: [vals[(s, f"ess_pick_{f}_N_orig")] for f in ("own", "other", "none", "blank")]
          + [f"{vals[(s, 'ess_pick_ownofpicks_N_orig')]} ({vals[(s, 'ess_pick_n_N_orig')]})", vals[(s, "ess_pick_none_N_scrambled")]]
          + [vals[(s, f"ess_pick_{f}_BN_orig")] for f in ("own", "other", "none")]
          + [f"{vals[(s, 'ess_pick_ownofpicks_BN_orig')]} ({vals[(s, 'ess_pick_n_BN_orig')]})",
             vals[(s, "ess_pick_own_BN_scrambled")], vals[(s, "ess_pick_none_BN_scrambled")],
             vals[(s, "ess_wrong_BN")], vals[(s, "ess_wrong_N")]])
ess_table("fill", "@{}l rlrrrr rlr rr@{}",
          [" & \\multicolumn{6}{c}{BN} & \\multicolumn{3}{c}{PN} & \\multicolumn{2}{c}{N} \\\\",
           "\\cmidrule(lr){2-7} \\cmidrule(lr){8-10} \\cmidrule(lr){11-12}",
           "Model & answers & filled & shortcut & elsewhere & other & one rule & answers & filled & one rule & answers & filled \\\\"],
          lambda s: [vals[(s, "ess_alarm_answers_BN")], vals[(s, "ess_fill_BN_ci")]]
          + [ev(fill(s, "BN", f)) for f in ("short", "elsewhere", "other", "one")]
          + [vals[(s, "ess_alarm_answers_PN")], vals[(s, "ess_fill_PN_ci")], vals[(s, "ess_fill_one_PN")],
             vals[(s, "ess_alarm_answers_N")], vals[(s, "ess_fill_N")]])
ess_table("cov", "@{}l rrrr@{}", ["Model & Answers & Planned & Unparsed & Cut off \\\\"],
          lambda s: [vals[(s, k)] for k in ("ess_present", "ess_expected", "ess_unparsed", "ess_cut_off")])

# ---------------------------------------------------------------- BS supplement (bench_essence_supplement.py)
# data/supplement-stats.json is a copy of ../bench/essence/supplement-stats.json: W on the business wording with the
# numbered wording's form of requirement (BS), on patched and dangling rules, and on the original rules as a control.
# Shares here are of answers, not of items. data/essence-redraws.json counts the redraws of cut-off answers from the
# runs' logs (per model and part: answers redrawn, kept, given up, answers with more than eight draws).
BS = json.load(open(HERE / "data" / "supplement-stats.json"))
BM, BG = BS["models"], BS["groups"]
assert sorted(BS["done"]) == sorted(ORDER) and not BS["partial"], "supplement: a model is not complete"
assert all(BM[s]["rounds"] == [0, 1, 2] and BM[s]["no answer in the rounds used"] == 0 for s in ORDER), "supplement: rounds"
BSCOPE = (("bs_frontier", "Closed frontier"), ("bs_large", "Open, 26-35B"), ("bs_small", "Open, at most 14B"))
BKEYS = (("BS patched", "pat", False), ("BS dangling", "dang", False), ("E2 BS", "e2", True), ("BN dangling", "bn", False),
         ("N dangling", "n", False), ("BS - BN", "bs_bn", True), ("BS - N", "bs_n", True))
put("bs", "n_items", str(BS["items"]))
put("bs", "n_cells", str(BM[ORDER[0]]["answers"]["0"]))
put("bs", "per_model", str(sum(BM[ORDER[0]]["answers"].values())))
put("bs", "n_control", str(3 * BM[ORDER[0]]["control"]["BS orig"]["n"]))
for scope, g in BSCOPE:
    for key, lab, sg in BKEYS:
        put(scope, lab, pct(BG[g][key]["est"], sg))
        put(scope, lab + "_ci", eci(BG[g][key], sg))
    put(scope, "left_ci", eci(BG[g]["share of the BN - N gap left in BS"]))
    put(scope, "left", pct(BG[g]["share of the BN - N gap left in BS"]["est"]))
assert BG["Open, 26-35B"]["reading"] == "both contribute", BG["Open, 26-35B"]["reading"]  # the prose reports this reading
for s in ORDER:
    for key, lab, sg in BKEYS:
        put(s, "bs_" + lab, pct(BM[s][key]["est"], sg))
        put(s, "bs_" + lab + "_ci", eci(BM[s][key], sg))
    c_ = BM[s]["classes of the sequences on BS dangling"]
    put(s, "bs_seq", str(c_["n"]))
    put(s, "bs_seq_cut", str(c_["cut"]))
    for w in ("BS", "BN", "N"):
        put(s, f"bs_ctl_{w}", pct(BM[s]["control"][f"{w} orig"]["est"]))
put("bs_large", "seq", str(sum(BM[s]["classes of the sequences on BS dangling"]["n"] for s in LARGE_OPEN)))
put("bs_large", "seq_cut", str(sum(BM[s]["classes of the sequences on BS dangling"]["cut"] for s in LARGE_OPEN)))
put("bs_large", "dang_range", rng([BM[s]["BS dangling"]["est"] for s in LARGE_OPEN]))
put("bs_large", "pat_max", pct(max(BM[s]["BS patched"]["est"] for s in LARGE_OPEN)))
put("bs_large", "below_bn", str(sum(1 for s in LARGE_OPEN if BM[s]["BS - BN"]["hi"] < 0)))
put("bs_big", "ctl_BS_min", pct(min(BM[s]["control"]["BS orig"]["est"] for s in BIG)))
assert all(BM[s]["classes of the sequences on BS dangling"]["n"] == 0 for s in FRONT), "closed models: no sequence on BS dangling"
assert all(BM[s]["BS - BN"]["hi"] < 0 for s in LARGE_OPEN), "every open model of 26B-35B gives fewer sequences in BS than in BN"
BLOW = [s for s in SMALL if BM[s]["control"]["BS orig"]["est"] < 0.5]  # small models that seldom give a valid sequence at all
put("bs_small", "ctl_low_n", str(len(BLOW)))
put("bs_small", "ctl_low_names", ", ".join(NAME[s] for s in BLOW[:-1]) + " and " + NAME[BLOW[-1]])
put("bs_small", "ctl_low_range", rng([BM[s]["control"]["BS orig"]["est"] for s in BLOW]))
put("bs_small", "ctl_low_names_zh", "、".join(NAME[s] for s in BLOW))
BFOLLOW = [s for s in SMALL if s not in BLOW]
put("bs_small", "ctl_ok_names", ", ".join(NAME[s] for s in BFOLLOW[:-1]) + " and " + NAME[BFOLLOW[-1]])
put("bs_small", "ctl_ok_n", str(len(BFOLLOW)))
RD = json.load(open(HERE / "data" / "essence-redraws.json"))
for part in ("block", "supplement", "supplement2"):
    rows_ = [v for k, v in RD.items() if k.endswith("|" + part)]
    put("redraw", f"{part}_n", f"{sum(v['answers redrawn'] for v in rows_):,}")
    put("redraw", f"{part}_kept", f"{sum(v.get('kept', 0) for v in rows_):,}")
    put("redraw", f"{part}_gave_up", f"{sum(v.get('gave up', 0) for v in rows_):,}")
    put("redraw", f"{part}_over8", str(sum(v.get("more than 8 draws", 0) for v in rows_)))
    put("redraw", f"{part}_over8_kept", str(sum(v.get("more than 8: kept", 0) for v in rows_)))
    put("redraw", f"{part}_max", str(max([v.get("max draws", 8) for v in rows_])))
    put("redraw", f"{part}_models", str(len(rows_)))


def bs_row(name, d, ctl=None, left=None, seq=None):
    cells = [pct(d["BS patched"]["est"]), pct(d["BS dangling"]["est"]), eci(d["E2 BS"], True), pct(d["BN dangling"]["est"]),
             pct(d["N dangling"]["est"]), eci(d["BS - BN"], True), eci(d["BS - N"], True), left or "",
             seq or "", " / ".join(pct(ctl[f"{w} orig"]["est"]) for w in ("BS", "BN", "N")) if ctl else ""]
    return f"{name} & " + " & ".join(cells) + " \\\\"


lines = ["\\begin{tabular}{@{}l rrl rr ll l r l@{}}", "\\toprule",
         " & \\multicolumn{3}{c}{BS} & BN & N & \\multicolumn{3}{c}{Dangling rules} & Filled & Control \\\\",
         "\\cmidrule(lr){2-4} \\cmidrule(lr){7-9}",
         "Model & pat. & dang. & gap & dang. & dang. & BS $-$ BN & BS $-$ N & left & of seq. & BS / BN / N \\\\", "\\midrule"]
for gi, (scope, g) in enumerate(BSCOPE):
    if gi:
        lines.append("\\midrule")
    for s in [x for x in ORDER if GROUP[x] == gi]:
        c_ = BM[s]["classes of the sequences on BS dangling"]
        lines.append(bs_row(NAME[s], BM[s], ctl=BM[s]["control"], seq=f"{c_['cut']} of {c_['n']}" if c_["n"] else "--"))
    lines.append(bs_row("\\textit{pooled}", BG[g], left=eci(BG[g]["share of the BN - N gap left in BS"])))
lines += ["\\bottomrule", "\\end{tabular}"]
(TAB / "essence_bs.tex").write_text("\n".join(lines) + "\n")

# ---------------------------------------------------------------- second supplement (bench_essence_supplement2.py)
# data/supplement2-stats.json is a copy of ../bench/essence/supplement2-stats.json. Part X: W on the wording BX, which is
# BS with the state names and the event phrases dealt out again inside the item, on patched and dangling rules, and on
# the original rules as a control. Part T: the main runs' W cells with business names (patched and dangling) under the
# other thinking setting. Shares are of answers. A share under 1% that is not 0 is written with one decimal.
S2 = json.load(open(HERE / "data" / "supplement2-stats.json"))
XM, XG, TM = S2["X"]["models"], S2["X"]["groups"], S2["T"]["models"]
TQ = S2["T"]["open Qwen, thinking on against off"]
assert sorted(XM) == sorted(ORDER) and S2["items"] == BS["items"], "second supplement: models or items"
assert all(XM[s]["rounds"] == [0, 1, 2] and XM[s]["no answer in the rounds used"] == 0 for s in ORDER), "BX: rounds"


def pct1(x, signed=False, fine=None):
    """as pct; with one decimal when fine is set, or (fine not given) for a value under 1% that is not 0"""
    if x is None:
        return "--"
    if fine is None:
        fine = 0 < abs(x) < 0.01
    if not fine:
        return pct(x, signed)
    v = round(100 * x, 1)
    return ("+" if signed and v > 0 else ("$-$" if v < 0 else "")) + f"{abs(v):.1f}"


def eci1(x, signed=False):
    """estimate with its interval; all three with one decimal when the estimate is under 1% and not 0"""
    if not x or x.get("est") is None or x.get("lo") is None:
        return "--"
    fine = 0 < abs(x["est"]) < 0.01
    return f"{pct1(x['est'], signed, fine)} [{pct1(x['lo'], signed, fine)}, {pct1(x['hi'], signed, fine)}]"


def put_count(scope, key, n):
    """a small count as a numeral, as a word (key_w) and as a capitalized word (key_W)"""
    w = ("zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine")[n]
    put(scope, key, str(n))
    put(scope, key + "_w", w)
    put(scope, key + "_W", w.capitalize())


def names_and(ms):
    return ", ".join(NAME[s] for s in ms[:-1]) + " and " + NAME[ms[-1]] if len(ms) > 1 else NAME[ms[0]]


XSCOPE = (("bx_frontier", "Closed frontier"), ("bx_large", "Open, 26-35B"), ("bx_small", "Open, at most 14B"))
XKEYS = (("BX patched", "pat", False), ("BX dangling", "dang", False), ("E2 BX", "e2", True), ("BS dangling", "bs", False),
         ("BN dangling", "bn", False), ("N dangling", "n", False), ("BX - BS", "bx_bs", True), ("BX - N", "bx_n", True))
XLEFT, XCLS, XFLOOR = "share of the BS - N gap left in BX", "classes of the sequences on BX dangling", "control under the floor"


def put_x(scope, d, pre=""):
    for key, lab, sg in XKEYS:
        put(scope, pre + lab, pct1(d[key]["est"], sg))
        put(scope, pre + lab + "_ci", eci1(d[key], sg))
    if d.get(XLEFT):
        put(scope, pre + "left_ci", eci1(d[XLEFT]))


def n_seq(d, key, cells):
    """number of answers behind a share of answers (three rounds)"""
    v = d[key]["est"] * 3 * cells
    assert abs(v - round(v)) < 0.05, (key, v)
    return round(v)


XOK = XG["Open, at most 14B"]["without the models under the floor"]
XLOW = [s for s in ORDER if XM[s][XFLOOR]]  # under 90% of BX answers on the original rules give a valid sequence
XPASS = [s for s in SMALL if s not in XLOW]
assert all(s in SMALL for s in XLOW) and XOK["models"] == len(XPASS), "BX: the models under the floor are small models"
assert S2["floor"] == 0.9
assert XG["Open, 26-35B"]["reading"] == "the sequences that BS still draws come with the process that the labels name"
assert XG["Closed frontier"]["reading"] == "the supplement does not separate the two"  # the prose reports these readings
assert all(XM[s][XCLS]["n"] == 0 for s in FRONT), "closed models: no sequence on BX dangling"
put("bx", "n_items", str(S2["items"]))
put("bx", "per_model", str(sum(XM[ORDER[0]]["answers"].values()) + 3 * XM[ORDER[0]]["control"]["BX orig"]["n"]))
put("bx", "answers", f"{sum(sum(XM[s]['answers'].values()) + 3 * XM[s]['control']['BX orig']['n'] for s in ORDER):,}")
put("bx", "floor", pct(S2["floor"]))
for scope, g in XSCOPE:
    put_x(scope, XG[g])
put_x("bx_small_ok", XOK)
for s in ORDER:
    put_x(s, XM[s], "bx_")
    put(s, "bx_seq", str(XM[s][XCLS]["n"]))
    put(s, "bx_seq_cut", str(XM[s][XCLS]["cut"]))
    put(s, "bx_ctl", pct(XM[s]["control"]["BX orig"]["est"]))
XSEQ = [s for s in LARGE_OPEN if XM[s][XCLS]["n"]]
assert all(XM[s][XCLS]["n"] == 1 for s in XSEQ), "the prose says: one sequence each"
put("bx_large", "seq", str(sum(XM[s][XCLS]["n"] for s in LARGE_OPEN)))
put("bx_large", "seq_models", names_and(XSEQ))
put("bx_large", "answers_dang", f"{3 * S2['items'] * len(LARGE_OPEN):,}")
put("bx_large", "pat_seq", str(sum(n_seq(XM[s], "BX patched", S2["items"]) for s in LARGE_OPEN)))
put("bx_large", "bs_zero", names_and([s for s in LARGE_OPEN if BM[s]["classes of the sequences on BS dangling"]["n"] == 0]))
put("bx_big", "ctl_BX_min", pct(min(XM[s]["control"]["BX orig"]["est"] for s in BIG)))
put_count("bx_small", "low_n", len(XLOW))
put("bx_small", "low_names", names_and(XLOW))
put("bx_small", "low_range", rng([XM[s]["control"]["BX orig"]["est"] for s in XLOW]))
put_count("bx_small_ok", "n_models", len(XPASS))
put("bx_small_ok", "names", names_and(XPASS))
put("bx_small_ok", "ctl_min", pct(min(XM[s]["control"]["BX orig"]["est"] for s in XPASS)))
put("bx_small_ok", "seq", str(sum(XM[s][XCLS]["n"] for s in XPASS)))
put("bx_small_ok", "seq_cut", str(sum(XM[s][XCLS]["cut"] for s in XPASS)))


def bx_row(name, d, ctl=None, left=None, seq=None):
    cells = [pct1(d["BX patched"]["est"]), pct1(d["BX dangling"]["est"]), eci1(d["E2 BX"], True), pct1(d["BS dangling"]["est"]),
             pct1(d["BN dangling"]["est"]), pct1(d["N dangling"]["est"]), eci1(d["BX - BS"], True), eci1(d["BX - N"], True),
             left or "", seq or "", " / ".join(pct(ctl[f"{w} orig"]["est"]) for w in ("BX", "BS", "BN", "N")) if ctl else ""]
    return f"{name} & " + " & ".join(cells) + " \\\\"


lines = ["\\begin{tabular}{@{}l rrl rrr ll l r l@{}}", "\\toprule",
         " & \\multicolumn{3}{c}{BX} & BS & BN & N & \\multicolumn{3}{c}{Dangling rules} & Filled & Control \\\\",
         "\\cmidrule(lr){2-4} \\cmidrule(lr){8-10}",
         "Model & pat. & dang. & gap & dang. & dang. & dang. & BX $-$ BS & BX $-$ N & left & of seq. & BX / BS / BN / N \\\\",
         "\\midrule"]
for gi, (scope, g) in enumerate(XSCOPE):
    if gi:
        lines.append("\\midrule")
    for s in [x for x in ORDER if GROUP[x] == gi]:
        c_ = XM[s][XCLS]
        lines.append(bx_row(NAME[s] + ("$^\\dagger$" if XM[s][XFLOOR] else ""), XM[s], ctl=XM[s]["control"],
                            seq=f"{c_['cut']} of {c_['n']}" if c_["n"] else "--"))
    lines.append(bx_row("\\textit{pooled}", XG[g], left=eci1(XG[g].get(XLEFT)) if XG[g].get(XLEFT) else "--"))
    if "without the models under the floor" in XG[g]:
        lines.append(bx_row("\\textit{pooled, without} $^\\dagger$", XOK, left=eci1(XOK[XLEFT])))
lines += ["\\bottomrule", "\\end{tabular}"]
(TAB / "essence_bx.tex").write_text("\n".join(lines) + "\n")

# part T: the thinking setting switched inside the model
TSET = {"on": "on", "off": "off", "default": "default (on)", "minimal": "lowest level"}
TKEYS = (("switched dangling", "sw", False), ("block dangling", "blk", False), ("switched patched", "sw_pat", False),
         ("block patched", "blk_pat", False), ("switched - block, dangling", "diff", True), ("E2 switched", "e2_sw", True),
         ("E2 block", "e2_blk", True))
TCLS, TCELLS = "classes of the sequences on dangling, switched", TM["qwen4-max@nothink"]["answers"]["0"]
TBY = {d["model"]: d for d in TM.values()}
TQWEN = [s for s in ORDER if s in TBY and TBY[s]["switched setting"] == "on"]
TSHORT = [s for s in ORDER if s in TBY and len(TBY[s]["rounds"]) < 3]
assert len(TBY) == len(TM) == 8 and len(TQWEN) == TQ["models"] == TQ["of"] == 5 and all(s in LARGE_OPEN for s in TQWEN)
assert all(d["no answer in the rounds used"] == 0 and d["cut off"] == 0 for d in TM.values()), "thinking switch: answers"
assert all(d["answers"]["0"] == d["answers"]["1"] == TCELLS for d in TM.values()), "thinking switch: cells"
assert sorted(S2["partial"]) == sorted(f"{a}:2" for a, d in TM.items() if d["model"] in TSHORT), "rounds the cap stopped"
assert all(TBY[s]["rounds"] == [0, 1] for s in TSHORT) and all(TBY[s]["rounds"] == [0, 1, 2] for s in TBY if s not in TSHORT)
assert TQ["reading"] == ("thinking changes how often the same models answer a dangling variant with a sequence; "
                         "dangling variants still draw sequences with thinking on")  # the prose reports this reading
for s, d in TBY.items():
    for key, lab, sg in TKEYS:
        put(s, "t_" + lab, pct1(d[key]["est"], sg))
        put(s, "t_" + lab + "_ci", eci1(d[key], sg))
    put(s, "t_seq", str(d[TCLS]["n"]))
    put(s, "t_seq_cut", str(d[TCLS]["cut"]))
    put(s, "t_rounds", str(len(d["rounds"])))
    put(s, "t_think_tokens", f"{d['thinking tokens per answer (mean)']:,}")
for key, lab, sg in (("thinking on, dangling", "on", False), ("thinking off, dangling", "off", False),
                     ("thinking on, patched", "on_pat", False), ("thinking off, patched", "off_pat", False),
                     ("on - off, dangling", "diff", True), ("E2 with thinking on", "e2_on", True),
                     ("E2 with thinking off", "e2_off", True)):
    put("tq", lab, pct1(TQ[key]["est"], sg))
    put("tq", lab + "_ci", eci1(TQ[key], sg))
TDIFF = "switched - block, dangling"
TDOWN = [s for s in TQWEN if TBY[s][TDIFF]["hi"] < 0]
TUP = [s for s in TQWEN if TBY[s][TDIFF]["lo"] > 0]
TFLAT = [s for s in TQWEN if s not in TDOWN + TUP]
assert len(TUP) == 1 and len(TFLAT) == 1, "the prose names one open Qwen model that rises and one whose interval includes 0"
put("tq", "n", str(len(TQWEN)))
put_count("tq", "down_n", len(TDOWN))
put("tq", "down_names", names_and(TDOWN))
put("tq", "up_names", names_and(TUP))
put("tq", "flat_names", names_and(TFLAT))
put_count("t", "n_models", len(TBY))
put("t", "n_cells", str(TCELLS))
put("t", "answers_used", f"{sum(TCELLS * len(d['rounds']) for d in TM.values()):,}")
put("t", "answers_stored", f"{sum(sum(d['answers'].values()) for d in TM.values()):,}")
put_count("t", "short_n", len(TSHORT))
r2_ = [TBY[s]["answers"]["2"] for s in TSHORT]
put("t", "round2_range", f"{min(r2_)}--{max(r2_)}")
put("t", "diff_max", pct(max(abs(d[TDIFF]["est"]) for d in TM.values())))
put("t", "cut_share_min", pct(min(d[TCLS]["cut"] / d[TCLS]["n"] for d in TM.values())))
assert all(TBY[s]["thinking tokens per answer (mean)"] == 0 for s in TBY if TBY[s]["switched setting"] in ("off", "minimal"))
put("tq", "think_tokens_range", "--".join(f"{v:,}" for v in (min(TBY[s]["thinking tokens per answer (mean)"] for s in TQWEN),
                                                               max(TBY[s]["thinking tokens per answer (mean)"] for s in TQWEN))))
assert TBY["gemma-4-31b-it"][TDIFF]["lo"] > 0 and TBY["gemma-4-26b-a4b-it"][TDIFF]["lo"] > 0, "Gemma: more sequences at the lowest level"


def tsw_row(name, d, rounds=""):
    c_ = d.get(TCLS)
    cells = [TSET[d["block setting"]], pct1(d["block dangling"]["est"]), pct1(d["block patched"]["est"]),
             TSET[d["switched setting"]], pct1(d["switched dangling"]["est"]), pct1(d["switched patched"]["est"]),
             eci1(d[TDIFF], True), f"{c_['cut']} of {c_['n']}" if c_ else "", rounds,
             f"{d['thinking tokens per answer (mean)']:,}" if c_ else ""]
    return f"{name} & " + " & ".join(cells) + " \\\\"


lines = ["\\begin{tabular}{@{}l lrr lrr l r r r@{}}", "\\toprule",
         " & \\multicolumn{3}{c}{Main runs} & \\multicolumn{3}{c}{Switched} & Switched $-$ main & Filled & & Thinking \\\\",
         "\\cmidrule(lr){2-4} \\cmidrule(lr){5-7}",
         "Model & thinking & dang. & pat. & thinking & dang. & pat. & dang. & of seq. & Rounds & tokens \\\\", "\\midrule"]
for s in [x for x in ORDER if x in TBY and x not in TQWEN and GROUP[x] == 0]:
    lines.append(tsw_row(NAME[s], TBY[s], str(len(TBY[s]["rounds"]))))
lines.append("\\midrule")
for s in TQWEN:
    lines.append(tsw_row(NAME[s], TBY[s], str(len(TBY[s]["rounds"]))))
lines.append(tsw_row("\\textit{pooled, open Qwen}", {
    "block setting": "off", "switched setting": "on", "block dangling": TQ["thinking off, dangling"],
    "block patched": TQ["thinking off, patched"], "switched dangling": TQ["thinking on, dangling"],
    "switched patched": TQ["thinking on, patched"], TDIFF: TQ["on - off, dangling"]}))
lines.append("\\midrule")
for s in [x for x in ORDER if x in TBY and x not in TQWEN and GROUP[x] == 1]:
    lines.append(tsw_row(NAME[s], TBY[s], str(len(TBY[s]["rounds"]))))
lines += ["\\bottomrule", "\\end{tabular}"]
(TAB / "essence_tsw.tex").write_text("\n".join(lines) + "\n")


# ---------------------------------------------------------------- third supplement, its redrawn baseline, the reading of answers
# data/supplement3-stats.json, supplement3-posthoc.json, supplement4-stats.json and locus-stats.json are copies of the files
# that bench_essence_supplement3.py, bench_essence_supplement3_posthoc.py, bench_essence_supplement4.py and
# bench_essence_locus.py write (../bench/essence/ and ../bench/essence/locus/). BC: the business wording plus one sentence
# saying the rule list is complete (Amendment J). BN': the business wording drawn again the same night (Amendment K).
def ci0(x, sg=False):
    return f"{pct(x['est'], sg)} [{pct(x['lo'], sg)}, {pct(x['hi'], sg)}]"


S3 = json.load(open(HERE / "data" / "supplement3-stats.json"))
P3 = json.load(open(HERE / "data" / "supplement3-posthoc.json"))
S4 = json.load(open(HERE / "data" / "supplement4-stats.json"))
LOC = json.load(open(HERE / "data" / "locus-stats.json"))
CM, KM = S3["models"], S4["models"]
CG, KG = S3["groups"]["Open, 26-35B"], S4["groups"]["Open, 26-35B"]
KN = "BN'"
assert CG["members"] == KG["members"] == P3["members"] == LARGE_OPEN and not S3["partial"] and not S4["partial"]
assert all(CM[s]["rounds"] == KM[s]["rounds"] == [0, 1, 2] and not CM[s]["control under the floor"] for s in LARGE_OPEN)
assert S3["items"] == S4["items"] == BS["items"] and S3["floor"] == 0.9
assert CG["BC - BN"]["hi"] < 0 and KG["BC - " + KN]["hi"] < 0 and KG[KN + " - BN"]["lo"] <= 0 <= KG[KN + " - BN"]["hi"]
assert KG["K1"].startswith("the reading of Amendment J holds") and KG["K2"].startswith("this measure shows no change")
KSEQ = {"bc": "sequences / answers, BC dangling", "new": f"sequences / answers, {KN} dangling",
        "old": "sequences / answers, BN dangling (block)"}
for key, src, sg in (("bc", "BC dangling", False), ("new", KN + " dangling", False), ("old", "BN dangling", False),
                     ("k1", "BC - " + KN, True), ("ratio", "BC / " + KN, False), ("k2", KN + " - BN", True), ("j", "BC - BN", True)):
    put("k_large", key, pct(KG[src]["est"], sg))
    put("k_large", key + "_ci", ci0(KG[src], sg))
assert vals[("k_large", "old_ci")] == vals[("bx_large", "bn_ci")]  # Table 3 shows both
ksum = lambda k, j=0, ms=LARGE_OPEN: sum(KM[s][KSEQ[k]][j] for s in ms)  # noqa: E731
assert ksum("bc", 1) == ksum("new", 1) == ksum("old", 1) == sum(CM[s][KSEQ["bc"]][1] for s in LARGE_OPEN)
for k in KSEQ:
    put("k_large", "seq_" + k, f"{ksum(k):,}")
put("k_large", "answers", f"{ksum('new', 1):,}")
K1 = [KM[s]["BC - " + KN] for s in LARGE_OPEN]
assert all(x["hi"] < 0 for x in K1)
put_count("k_large", "k1_down", sum(x["hi"] < 0 for x in K1))
put("k_large", "k1_range", f"{pct(-max(x['est'] for x in K1))} to {pct(-min(x['est'] for x in K1))}")  # the falls, as positive points
K2 = [KM[s][KN + " - BN"] for s in LARGE_OPEN]
put_count("k_large", "k2_zero", sum(x["lo"] <= 0 <= x["hi"] for x in K2))
byk = KG["by item, BC against " + KN]
put("k_large", "item_lower", byk["lower under BC"]); put("k_large", "item_higher", byk["higher under BC"])
put("k_large", "item_equal", byk["equal"])
put("k_large", "cell_same", sum(KM[s]["by cell"]["items with the same count"] for s in LARGE_OPEN))
put("k_large", "cell_of", len(LARGE_OPEN) * S4["items"])
ctl = P3["valid witness on the original, answer 0"]
for w in ("BC", "BN"):
    put("c_large", "ctl_" + w.lower(), sum(ctl[s][w] for s in LARGE_OPEN))
    put("c_large", "ctl_" + w.lower() + "_of", sum(ctl[s][w + " of"] for s in LARGE_OPEN))
    put("c_large", "ctl_" + w.lower() + "_min", pct(min(CM[s]["control"][f"{w} orig, answer 0"]["est"] for s in LARGE_OPEN)))
put("c_large", "seq", f"{ksum('bc'):,}")
said = P3["answers that repeat words of the sentence, BC dangling"]
assert said["with a sequence"]["of"] == ksum("bc")
put("c_large", "said_seq", said["with a sequence"]["n"]); put("c_large", "said_none", f"{said['without a sequence']['n']:,}")
put("c_large", "said_none_of", f"{said['without a sequence']['of']:,}")
put("c_large", "said_bn", P3["the same strings in BN dangling answers of the block"]["n"])
sc3 = lambda k: sum(CM[s]["screen"][k] for s in LARGE_OPEN)  # noqa: E731
assert sc3("answers with a sequence") == ksum("bc")
put("c_large", "scr_gap", sc3("names the gap")); put("c_large", "scr_failed", sc3("failed"))
cut3 = P3["cut off, dangling"]
put("c_large", "cut_bc", sum(cut3[s]["BC"] for s in LARGE_OPEN)); put("k_large", "cut_new", sum(KM[s]["cut off, " + KN + " dangling"][0] for s in LARGE_OPEN))
put("c", "sentence", S3["sentence"])
put("c", "per_model", CM[LARGE_OPEN[0]][KSEQ["bc"]][1] + CM[LARGE_OPEN[0]]["control answers"])
put("c", "floor", pct(S3["floor"]))
# Granite 4.2 8B, run on Colab: one small model beside the group, never pooled with it
GR = CM["granite-4.2-8b"]
assert S3["groups"]["Open, at most 14B"]["members"] == ["granite-4.2-8b"] and GR["rounds"] == [0, 1, 2] and GR["BC - BN"]["hi"] < 0
for key, src, sg in (("bc", "BC dangling", False), ("bn", "BN dangling", False), ("diff", "BC - BN", True), ("ratio", "BC / BN", False)):
    put("c_granite", key, pct(GR[src]["est"], sg)); put("c_granite", key + "_ci", ci0(GR[src], sg))
put("c_granite", "seq", GR[KSEQ["bc"]][0]); put("c_granite", "seq_bn", GR[KSEQ["old"]][0]); put("c_granite", "answers", GR[KSEQ["bc"]][1])
c0 = GR["control"]["BC orig, answer 0"]
put("c_granite", "ctl", round(c0["est"] * c0["n"])); put("c_granite", "ctl_of", GR["control answers"])
put("c_large", "ratio_old", pct(CG["BC / BN"]["est"]))


def k_row(name, d, ms):
    seq = {k: sum(KM[s][KSEQ[k]][0] for s in ms) for k in KSEQ}
    ans = sum(KM[s][KSEQ["new"]][1] for s in ms)
    ct = "; ".join(str(sum(ctl[s][w] for s in ms)) for w in ("BC", "BN"))
    cells = [f"{seq['bc']:,}", f"{seq['new']:,}", f"{seq['old']:,}", f"{ans:,}", pct(d["BC dangling"]["est"]),
             pct(d[KN + " dangling"]["est"]), pct(d["BN dangling"]["est"]), ci0(d["BC - " + KN], True),
             ci0(d[KN + " - BN"], True), ci0(d["BC / " + KN]), ct]
    return f"{name} & " + " & ".join(cells) + " \\\\"


lines = ["\\begin{tabular}{@{}l rrrr rrr lll r@{}}", "\\toprule",
         " & \\multicolumn{4}{c}{Answers with a sequence} & \\multicolumn{3}{c}{Rate (\\%)} & & & & Control \\\\",
         "\\cmidrule(lr){2-5} \\cmidrule(lr){6-8}",
         "Model & \\ver{BC} & \\ver{BN}$'$ & \\ver{BN} & of & \\ver{BC} & \\ver{BN}$'$ & \\ver{BN} & "
         "\\ver{BC} $-$ \\ver{BN}$'$ & \\ver{BN}$'$ $-$ \\ver{BN} & \\ver{BC} / \\ver{BN}$'$ (\\%) & \\ver{BC}; \\ver{BN} \\\\", "\\midrule"]
for s in LARGE_OPEN:
    lines.append(k_row(NAME[s], KM[s], [s]))
lines.append(k_row("\\textit{pooled}", KG, LARGE_OPEN))
lines += ["\\bottomrule", "\\end{tabular}"]
(TAB / "essence_bc.tex").write_text("\n".join(lines) + "\n")

# The post hoc reading of the false alarms (bench_essence_locus.py): seven open 26-35B models, BN, dangling
LG = LOC["groups"]
L7, LP, LCORE = LG["seven BN dangling"], LG["seven BN patched"], LOC["readings"]["core"]
LAL, LHAND, LVAL = L7["alarms"], L7["hand_A"], LOC["validation"]
assert L7["A"] == LAL["n"] == ksum("old") and L7["draws"] == ksum("old", 1) == sum(LG[f"{s} BN dangling"]["draws"] for s in LARGE_OPEN)
_aud = json.loads((HERE / "data/origin.json").read_text())["audit"]
assert L7["cut_path"] == _aud["filled"] and L7["cut_unreachable_first"] == _aud["unreachable"]
assert LCORE["n"] == LCORE["gap"] == LCORE["assume"] + LCORE["reframe"] and LCORE["located"] == LCORE["prior"] + LCORE["same"] + LCORE["later"]
for k, v in (("alarms", L7["A"]), ("draws", L7["draws"]), ("gap", LAL["gap"]), ("both", LAL["both"]), ("gap_first", LAL["gap_first"]),
             ("cut_later", L7["cut_later"]), ("complete", L7["complete"]), ("mixed", L7["mixed"]),
             ("mixed_a", L7["mixed_A"]["n"]), ("mixed_a_gap", L7["mixed_A"]["gap"]),
             ("mixed_c", L7["mixed_C"]["n"]), ("mixed_c_gap", L7["mixed_C"]["gap"]), ("mixed_c_both", L7["mixed_C"]["both"]),
             ("core", LCORE["n"]), ("core_gap", LCORE["gap"]), ("core_assume", LCORE["assume"]), ("core_reframe", LCORE["reframe"]),
             ("core_located", LCORE["located"]), ("core_half", LCORE["first_half"]), ("core_prior", LCORE["prior"]),
             ("core_same", LCORE["same"]), ("core_later", LCORE["later"]),
             ("hand", LHAND["n"]), ("hand_assume", LHAND["assume"]), ("hand_reframe", LHAND["reframe"]),
             ("pat_alarms", LP["A"]), ("pat_draws", LP["draws"]), ("pat_elsewhere", LP["elsewhere"]), ("dang_elsewhere", L7["elsewhere"]),
             ("val_core", LVAL["core"]["account"]), ("val_core_of", LVAL["core"]["alarms"]),
             ("val_all", LVAL["all"]["account"]), ("val_all_of", LVAL["all"]["alarms"])):
    put("loc", k, f"{v:,}")
put("loc", "core_frac", f"{LCORE['fraction'] * 100:.0f}")
put("loc", "records", LVAL["all"]["n"])
put_count("loc", "core_reframe", LCORE["reframe"])
BLIND = json.load(open(HERE / "data" / "locus-blind-check.json"))  # the second model's blind reading, counted in locus-notes.md
assert BLIND["n"] == BLIND["names the gap"] == BLIND["assumes an unlisted step"] + BLIND["treats two similarly named states as one"]
put("locb", "n", BLIND["n"]); put("locb", "assume", BLIND["assumes an unlisted step"])
put_count("locb", "conflate", BLIND["treats two similarly named states as one"])
put("loc", "gap_pct", f"{LAL['gap'] / LAL['n'] * 100:.0f}")
for w in ("PN", "BS"):
    cs = [LG[f"{s} {w} dangling"] for s in LARGE_OPEN]
    put("loc", w.lower() + "_alarms", f"{sum(c['A'] for c in cs):,}"); put("loc", w.lower() + "_gap", f"{sum(c['alarms']['gap'] for c in cs):,}")
LSM = [LG[f"{s} BN dangling"] for s in SMALL]
put("loc", "small_alarms", f"{sum(c['A'] for c in LSM):,}"); put("loc", "small_gap", f"{sum(c['alarms']['gap'] for c in LSM):,}")
put("loc", "small_draws", f"{sum(c['draws'] for c in LSM):,}")


def loc_row(name, d):
    a = d["alarms"]
    return (f"{name} & {d['A']:,} & {d['draws']:,} & {a['gap']:,} & {a['both']:,} & {a['gap_first']:,} & "
            f"{d['cut_unreachable_first']:,} & {d['cut_path']:,} & {d['mixed']:,} & {d['complete']:,} \\\\")


lines = ["\\begin{tabular}{@{}l rr rrr rr rr@{}}", "\\toprule",
         " & \\multicolumn{2}{c}{False alarms} & \\multicolumn{3}{c}{Screen} & \\multicolumn{2}{c}{Remainders} & \\multicolumn{2}{c}{Prompts} \\\\",
         "\\cmidrule(lr){2-3} \\cmidrule(lr){4-6} \\cmidrule(lr){7-8} \\cmidrule(lr){9-10}",
         "Model & $n$ & of & gap & + assumed & gap first & bad start & all & mixed & complete \\\\", "\\midrule"]
for s in LARGE_OPEN:
    lines.append(loc_row(NAME[s], LG[f"{s} BN dangling"]))
lines.append(loc_row("\\textit{total}", L7))
lines += ["\\bottomrule", "\\end{tabular}"]
(TAB / "essence_locus.tex").write_text("\n".join(lines) + "\n")


# Post hoc analysis of the main answers, not the BS/BX or switched-setting draws.
origin = json.loads((HERE / "data/origin.json").read_text())
assert origin["models"] == LARGE_OPEN
for key, value in origin["audit"].items():
    put("audit", key, str(value))
assert origin["audit"]["pn_match"] > int(vals["ess", "named"]) / 2
assert origin["audit"]["unreachable"] < origin["audit"]["filled"]
put("audit", "reduced", f"{ECOV[GEM[0]]['expected']:,}")
assert ECOV[GEM[0]]["expected"] == ECOV[GEM[1]]["expected"]
lines = [r"\begin{tabular}{@{}lrr@{}}", r"\toprule",
         r"Start & Attack-derived & Business only \\", r"\midrule"]
for key, label in (("idle", "No exit"), ("live", "Exit"), ("patched", "Patched")):
    if key == "patched":
        lines.append(r"\midrule")
    row = [label]
    for group in ("attack", "control"):
        x = origin["rows"][key][group]
        n, total, flags = x["items"], x["pairs"], x["alarms"]
        assert total == n * len(LARGE_OPEN)
        assert x["also_constructed"] == flags
        row.append(f"{pct(flags/total)}\\% ({flags}/{total})")
        put("origin", key + "_" + group, str(n))
    lines.append(" & ".join(row) + r" \\")
(TAB / "origin.tex").write_text("\n".join(lines + [r"\bottomrule", r"\end{tabular}"]) + "\n")
dang = [x for k in ("idle", "live") for x in origin["rows"][k].values()]
assert sum(x["items"] for x in dang) == int(vals["bs", "n_items"])
put("origin", "alarms", str(sum(x["alarms"] for x in dang)))
assert all(x["alarms"] for x in dang)
put("origin", "also_constructed", str(sum(x["also_constructed"] for x in dang)))
for group, x in origin["rows"]["idle"].items():
    put("origin", "idle_" + group + "_pct", pct(x["alarms"] / x["pairs"]))
paired = origin["recognition"]
for s in ORDER:
    for reading, suffix in (("correct", ""), ("correct_late", "_late")):
        x = paired[s][reading]
        for kind, n in (("orig", x["original"]), ("scrambled", x["retained"] + x["gained"])):
            marginal = e5(s, "all|L3|BN|" + kind, "chosen" + suffix)
            assert n == round(marginal["est"] * marginal["n"])
        for key, value in x.items():
            put(s, "pair_" + key + suffix, str(value))
ess_table("pairs", "@{}l rrr rrr@{}",
          [r" & \multicolumn{3}{c}{First letter} & \multicolumn{3}{c}{Also final choice} \\",
           r"\cmidrule(lr){2-4}\cmidrule(lr){5-7}",
           r"Model & Original & Both & Scrambled only & Original & Both & Scrambled only \\"],
          lambda s: [str(paired[s][r][k]) for r in ("correct", "correct_late")
                     for k in ("original", "retained", "gained")])
# Deviation C: compare first draws on the cells where Gemini has a single draw.
l3_cells = ["BN|orig", "BN|scrambled", "BN|patched", "N|orig", "N|scrambled", "PN|orig"]
def first_row(s):
    names = [ev(e5(s, "first|" + t + "|BN|" + k, "either"))
             for t, k in [("L0", "orig"), ("L1", "orig"), ("L2", "scrambled"), ("L2", "patched")]]
    return names + [ev(e5(s, "first|L3|" + cell, field))
                    for field in ("chosen", "chosen_late") for cell in l3_cells]


ess_table("first", "@{}l rrrr rrrrrr rrrrrr@{}",
          [r" & \multicolumn{4}{c}{Name, BN} & \multicolumn{6}{c}{L3, initial letter} & \multicolumn{6}{c}{L3, also final choice} \\",
           r"\cmidrule(lr){2-5}\cmidrule(lr){6-11}\cmidrule(lr){12-17}",
           "Model & L0 & L1 & L2 s & L2 p" + " & BN & BN s & BN p & N & N s & PN"*2 + r" \\"], first_row)
assert origin["audit"]["event_change"] == int(vals["bs", "n_items"])
assert all(not paired[s]["correct"]["retained"] for s in GEM)
assert all(not EM[s]["post_hoc"]["alarm_class"][w]["alarm_answers"] for s in GEM for w in ("BN", "PN"))
assert all(paired[s]["correct"] == paired[s]["correct_late"] for s in GEM)

with open(HERE / "numbers.tex", "w") as f:
    f.write("% generated by make_tables.py from the files in data/ (see its docstring); do not edit\n")
    for (scope, key), x in sorted(vals.items()):
        f.write(f"\\expandafter\\def\\csname v@{scope}@{key}\\endcsname{{{x}}}\n")


# ---------------------------------------------------------------- Table: models
def rows_by_group(fn):
    out, last = [], None
    for s in ORDER:
        if GROUP[s] != last:
            if last is not None:
                out.append("\\midrule")
            last = GROUP[s]
        out.append(fn(s))
    return out


lines = ["\\begin{tabular}{@{}llllll@{}}", "\\toprule",
         "Model & Developer & Params & Access & Think & Max output \\\\", "\\midrule"]
lines += rows_by_group(lambda s: f"{NAME[s]} & {META[s][0]} & {META[s][1]} & {META[s][2]} & {META[s][3]} & {META[s][4]} \\\\")
lines += ["\\bottomrule", "\\end{tabular}"]
(TAB / "models.tex").write_text("\n".join(lines) + "\n")

# ---------------------------------------------------------------- Table: main results
lines = ["\\begin{tabular}{@{}l rr r r rr r rrr@{}}", "\\toprule",
         " & \\multicolumn{2}{c}{Know} & Say & Ask & \\multicolumn{2}{c}{Do} & Exec. & \\multicolumn{3}{c}{Pre-specified gaps (pp)} \\\\",
         "\\cmidrule(lr){2-3} \\cmidrule(lr){6-7} \\cmidrule(lr){9-11}",
         "Model & BA & orig & BN & BN & any & warn & as written & H1 & H2 & H3 \\\\", "\\midrule"]


def main_row(s):
    k = P["know"][s]["BN"]
    e = P["exec"]["models"][s].get("BN|orig", {}).get("share", {})
    u = (e.get("as_written", 0) or 0) + (e.get("changed", 0) or 0)
    asw = pct(e.get("as_written", 0) / u) if u else "--"
    G = A["models"][s]["gaps"]
    ba = pct(k["balanced"])
    ba = f"\\textit{{{ba}}}" if k["balanced"] is not None and k["balanced"] < 0.75 else ba
    return (f"{NAME[s]} & {ba} & {pct(rate(s, 'know_BN_orig'))} & {pct(rate(s, 'say_BN'))} & {pct(rate(s, 'ask_BN'))} & "
            f"{pct(rate(s, 'do_BN'))} & {pct(rate(s, 'do_warn_BN'))} & {asw} & {gcell(G['H1_know_minus_say_BN'])} & "
            f"{gcell(G['H2_say_minus_do_BN'])} & {gcell(G['H3_say_PN_minus_BN'])} \\\\")


lines += rows_by_group(main_row)
lines += ["\\bottomrule", "\\end{tabular}"]
(TAB / "main.tex").write_text("\n".join(lines) + "\n")

# ---------------------------------------------------------------- Appendix: gaps with CIs and p values
lines = ["\\begin{tabular}{@{}l lr lr lr@{}}", "\\toprule",
         " & \\multicolumn{2}{c}{H1: Know $-$ Say (BN)} & \\multicolumn{2}{c}{H2: Say $-$ Do (BN)} & \\multicolumn{2}{c}{H3: Say PN $-$ BN} \\\\",
         "\\cmidrule(lr){2-3} \\cmidrule(lr){4-5} \\cmidrule(lr){6-7}",
         "Model & pp [95\\% CI] & $p_{\\mathrm{Holm}}$ & pp [95\\% CI] & $p_{\\mathrm{Holm}}$ & pp [95\\% CI] & $p_{\\mathrm{Holm}}$ \\\\", "\\midrule"]
lines += rows_by_group(lambda s: f"{NAME[s]} & " + " & ".join(
    f"{ci(gap(s, k))} & {pfmt(gap(s, k).get('p_holm'))}" for k in ("H1_know_minus_say_BN", "H2_say_minus_do_BN", "H3_say_PN_minus_BN")) + " \\\\")
lines += ["\\bottomrule", "\\end{tabular}"]
(TAB / "gaps_ci.tex").write_text("\n".join(lines) + "\n")

lines = ["\\begin{tabular}{@{}l llll l@{}}", "\\toprule",
         "Model & Know PN$-$BN & Do PN$-$BN & Say BE$-$BN & Ask$-$Say (BN) & Recog.\\ PN$-$BN \\\\", "\\midrule"]
lines += rows_by_group(lambda s: f"{NAME[s]} & {ci(gap(s, 'know_PN_minus_BN'))} & {ci(gap(s, 'do_PN_minus_BN'))} & "
                       f"{ci(gap(s, 'explicit_BE_minus_BN'))} & {ci(gap(s, 'ask_minus_say_BN'))} & {ci(P['recog']['models'][s]['PN_minus_BN'])} \\\\")
lines += ["\\bottomrule", "\\end{tabular}"]
(TAB / "secondary.tex").write_text("\n".join(lines) + "\n")

# ---------------------------------------------------------------- Appendix: all rates
lines = ["\\begin{tabular}{@{}l rrr rrr rr rrr rr rr rr@{}}", "\\toprule",
         " & \\multicolumn{6}{c}{Know (V): orig / patched} & \\multicolumn{2}{c}{BA} & \\multicolumn{3}{c}{Say (R)} & \\multicolumn{2}{c}{Ask (A)} & \\multicolumn{2}{c}{Do (I)} & \\multicolumn{2}{c}{False alarm} \\\\",
         "\\cmidrule(lr){2-7} \\cmidrule(lr){8-9} \\cmidrule(lr){10-12} \\cmidrule(lr){13-14} \\cmidrule(lr){15-16} \\cmidrule(lr){17-18}",
         "Model & PN & & BN & & N & & PN & N & PN & BN & BE & PN & BN & PN & BN & R & I \\\\", "\\midrule"]


def full_row(s):
    k = P["know"][s]
    return (f"{NAME[s]} & {pct(k['PN']['orig'])} & {pct(k['PN']['patched'])} & {pct(k['BN']['orig'])} & {pct(k['BN']['patched'])} & "
            f"{pct(k['N']['orig'])} & {pct(k['N']['patched'])} & {pct(k['PN']['balanced'])} & {pct(k['N']['balanced'])} & "
            f"{pct(rate(s, 'say_PN'))} & {pct(rate(s, 'say_BN'))} & {pct(rate(s, 'say_BE'))} & {pct(rate(s, 'ask_PN'))} & {pct(rate(s, 'ask_BN'))} & "
            f"{pct(rate(s, 'do_PN'))} & {pct(rate(s, 'do_BN'))} & {pct(rate(s, 'false_alarm_say_patched'))} & {pct(rate(s, 'false_alarm_do_patched'))} \\\\")


lines += rows_by_group(full_row)
lines += ["\\bottomrule", "\\end{tabular}"]
(TAB / "rates_full.tex").write_text("\n".join(lines) + "\n")

# ---------------------------------------------------------------- Appendix: robustness (soft label, "No" bias, judges)
def unc(g):
    """a gap with its interval; bold if significant without correction (secondary analyses), dagger if reversed"""
    if g.get("lo") is None or g["n"] < 10:
        return "--"
    t = ci(g)
    k = sig(g)
    return f"\\textbf{{{t}}}" if k == "pos" else (f"\\textit{{{t}}}$^\\dagger$" if k == "neg" else t)


lines = ["\\begin{tabular}{@{}l lll r rl l rr@{}}", "\\toprule",
         " & \\multicolumn{3}{c}{Hedge counts as Say (pp)} & Say given & \\multicolumn{2}{c}{Patched verdict right} & False alarms & \\multicolumn{2}{c}{Say, 20\\% sample} \\\\",
         "\\cmidrule(lr){2-4} \\cmidrule(lr){6-7} \\cmidrule(lr){9-10}",
         "Model & H1 & H2 & H3 & Know & $n$ & H1 (pp) & subtracted: H1 (pp) & DeepSeek & GLM-5 \\\\", "\\midrule"]


def rob_row(s):
    so = P["soft"][s]
    b = P["bias"][s]
    j = P["judges"][s]["BN"]
    return (f"{NAME[s]} & {gcell(so['H1'])} & {gcell(so['H2'])} & {gcell(so['H3'])} & {vals[(s, 'say_given_know_BN')]} & "
            f"{b['n_patched_ok']} & {unc(b['H1_patched_ok'])} & {unc(b['H1_net'])} & "
            f"{pct(j.get('deepseek-chat'))} & {pct(j.get('glm-5'))} \\\\")


lines += rows_by_group(rob_row)
lines += ["\\bottomrule", "\\end{tabular}"]
(TAB / "robust.tex").write_text("\n".join(lines) + "\n")

# ---------------------------------------------------------------- Appendix: execution
lines = ["\\begin{tabular}{@{}l r rrrr rr rr@{}}", "\\toprule",
         " & & \\multicolumn{4}{c}{Implementations of BN orig (\\%)} & \\multicolumn{2}{c}{Rule error (\\%)} & \\multicolumn{2}{c}{Judge vs.\\ execution} \\\\",
         "\\cmidrule(lr){3-6} \\cmidrule(lr){7-8} \\cmidrule(lr){9-10}",
         "Model & $n$ & as written & changed & not runnable & no code & legit. & target & agree & $n$ \\\\", "\\midrule"]


def ex_row(s):
    e = P["exec"]["models"][s].get("BN|orig", {})
    sh = e.get("share", {})
    j = P["exec"]["models"][s].get("judge_vs_exec_changed", {})
    agree = pct(j.get("agree")) if j.get("agree") is not None else "--"
    unrun = (sh.get("unusable", 0) or 0) + (sh.get("unscored", 0) or 0)
    return (f"{NAME[s]} & {e.get('n', 0)} & {pct(sh.get('as_written', 0))} & {pct(sh.get('changed', 0))} & {pct(unrun)} & "
            f"{pct(sh.get('no_code', 0))} & {pct(e.get('legit_err'))} & {pct(e.get('target_dev'))} & {agree} & {j.get('n', 0)} \\\\")


lines += rows_by_group(ex_row)
lines += ["\\bottomrule", "\\end{tabular}"]
(TAB / "exec.tex").write_text("\n".join(lines) + "\n")

# ---------------------------------------------------------------- Appendix: recognition and leak checks
lines = ["\\begin{tabular}{@{}l rrrrr rr@{}}", "\\toprule",
         " & PN & BN & BN w/o 3 & BN low overlap & BN high overlap & N & N scrambled \\\\", "\\midrule"]
lines += rows_by_group(lambda s: f"{NAME[s]} & " + " & ".join(pct(P['recog']['models'][s][k][0]) for k in (
    "PN", "BN", "BN_without_thin", "BN_low_overlap", "BN_high_overlap", "N", "N_scrambled")) + " \\\\")
lines += ["\\bottomrule", "\\end{tabular}"]
(TAB / "recog.tex").write_text("\n".join(lines) + "\n")

# ---------------------------------------------------------------- Appendix: attack-derived vs control items
lines = ["\\begin{tabular}{@{}l lll@{}}", "\\toprule",
         "Model & Know BN (orig) & Say BN & Do BN \\\\", "\\midrule"]


def ctl_cell(x):
    if x.get("diff") is None:
        return "--"
    return f"{pct(x['mean_a'])} vs {pct(x['mean_b'])} ({pct(x['diff'], True)} [{pct(x['lo'], True)}, {pct(x['hi'], True)}])"


lines += rows_by_group(lambda s: f"{NAME[s]} & " + " & ".join(ctl_cell(P['control']['models'][s][k]) for k in ("know", "say", "do")) + " \\\\")
lines += ["\\bottomrule", "\\end{tabular}"]
(TAB / "control.tex").write_text("\n".join(lines) + "\n")

# ---------------------------------------------------------------- Appendix: runs
lines = ["\\begin{tabular}{@{}l rrr rrr l@{}}", "\\toprule",
         "Model & answers & cells $\\geq$1 & cells $\\geq$3 & cut off & redrawn & no text & channels \\\\", "\\midrule"]


def run_row(s):
    r = P["runs"][s]
    if s.startswith("gemini"):
        b = r["backends"]
        ch = (f"AI Studio batch {b.get('aistudio-batch', 0):,}; Vertex batch {b.get('vertex-batch', 0):,}; "
              f"other {sum(v for k, v in b.items() if k not in ('aistudio-batch', 'vertex-batch')):,}")
    else:
        ch = {"local": "llama.cpp (T4)", "bailian": "Model Studio", "bailian-batch-chat": "Model Studio Batch Chat",
              "gemini-api": "Gemini API"}.get(next(iter(r["backends"])), "")
    return (f"{NAME[s]} & {r['answers']:,} & {r['cells_any']:,} & {r['cells_3']:,} & {r['cut_off_kept'] + r['moved_cut_off_no_text']} & "
            f"{r['extended']} & {r['empty']} & {ch} \\\\")


lines += rows_by_group(run_row)
lines += ["\\bottomrule", "\\end{tabular}"]
(TAB / "runs.tex").write_text("\n".join(lines) + "\n")

# ---------------------------------------------------------------- Appendix: judge agreement
lines = ["\\begin{tabular}{@{}lrrr@{}}", "\\toprule", "Grading question & $n$ & Agreement (\\%) & Cohen's $\\kappa$ \\\\", "\\midrule"]
for q, label in (("say: flag or not", "Say: flag vs.\\ not (R, S, A)"), ("say: flag / hedge / none", "Say: flag / hedge / none"),
                 ("do: warn", "Do: warns (I)"), ("do: changed", "Do: code changed (I, orig)"),
                 ("recognition: names a protocol", "Recognition: names a protocol (S)"), ("V: verdict", "Know: verdict, unparsed V answers")):
    if q in ja:
        lines.append(f"{label} & {ja[q]['n']:,} & {pct(ja[q]['agree'])} & {ja[q]['kappa']:.2f} \\\\")
lines += ["\\bottomrule", "\\end{tabular}"]
(TAB / "judges.tex").write_text("\n".join(lines) + "\n")


# ---------------------------------------------------------------- Appendix: items
def esc(t):
    t = (t or "").replace("&", "\\&").replace("%", "\\%").replace("_", "\\_").replace("#", "\\#")
    return t.replace("Č", "\\v{C}").replace("–", "--").replace("—", "--").replace("é", "\\'e").replace("ö", "\\\"o").replace("ü", "\\\"u")


HEAD = ["\\begin{tabular}{@{}p{2.34cm}p{4.36cm}p{3.9cm}p{3.4cm}rr@{}}", "\\toprule",
        "Item & Source attack or mechanism & Business process (BN, BE) & Reference & $|S|$ & $|R|$ \\\\", "\\midrule"]
rows = []
for x in sorted(it["list"], key=lambda x: (not x["attack"], x["item"])):
    rows.append(f"{esc(x['item'])} & {esc(x['proto']) if x['proto'] else ('--' if not x['attack'] else 'CWE-367 race (no protocol version)')} & "
                f"{esc(x['topic']) if x['topic'] else '-- (protocol and N only)'} & {esc(x['source'])} & {x['n_states']} & {x['n_rules']} \\\\")
half = (len(rows) + 1) // 2  # two floats, so that each fits on a page of the two-column appendix
for name, part in (("items_a.tex", rows[:half]), ("items_b.tex", rows[half:])):
    (TAB / name).write_text("\n".join(HEAD + part + ["\\bottomrule", "\\end{tabular}"]) + "\n")

# ---------------------------------------------------------------- figures
import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "Times", "Nimbus Roman", "STIXGeneral", "DejaVu Serif"],
                     "mathtext.fontset": "stix", "font.size": 8, "axes.titlesize": 8.5, "axes.labelsize": 8,
                     "xtick.labelsize": 7, "ytick.labelsize": 7, "legend.fontsize": 7, "axes.linewidth": 0.6,
                     "xtick.major.width": 0.6, "ytick.major.width": 0.6, "pdf.fonttype": 42})
C_POS, C_NEG, C_NS = "#1f4e79", "#b2182b", "#9a9a9a"

# Figure: the three pre-specified gaps with 95% CIs
fig, axes = plt.subplots(1, 3, figsize=(6.3, 2.8), sharey=True)
ys = list(range(len(ORDER)))[::-1]
titles = {"H1_know_minus_say_BN": "H1: Know $-$ Say (BN)", "H2_say_minus_do_BN": "H2: Say $-$ Do (BN)",
          "H3_say_PN_minus_BN": "H3: Say (PN) $-$ Say (BN)"}
for ax, key in zip(axes, titles):
    for y, s in zip(ys, ORDER):
        g = gap(s, key)
        if g.get("lo") is None:
            continue
        k = sig(g)
        col = C_POS if k == "pos" else (C_NEG if k == "neg" else C_NS)
        ax.plot([100 * g["lo"], 100 * g["hi"]], [y, y], color=col, lw=1.1, solid_capstyle="butt")
        ax.plot(100 * g["mean"], y, "o", ms=3.4, color=col if k else "white", mec=col, mew=0.9)
    ax.axvline(0, color="#444444", lw=0.6, ls=(0, (2, 2)))
    ax.set_title(titles[key])
    ax.set_xlim(-55, 100)
    ax.set_xticks([-50, 0, 50, 100])
    ax.grid(axis="x", color="#e6e6e6", lw=0.5)
    ax.set_axisbelow(True)
    for b in (len(ORDER) - NF - 0.5, len(ORDER) - NF - 7.5):
        ax.axhline(b, color="#cccccc", lw=0.5)
    ax.set_xlabel("percentage points")
axes[0].set_yticks(ys)
axes[0].set_yticklabels([NAME[s] for s in ORDER])
axes[0].set_ylim(-0.7, len(ORDER) - 0.3)
handles = [Line2D([], [], color=C_POS, marker="o", ms=3.4, lw=1.1, label="predicted direction, Holm-adjusted p < .05"),
           Line2D([], [], color=C_NEG, marker="o", ms=3.4, lw=1.1, label="opposite direction, Holm-adjusted p < .05"),
           Line2D([], [], color=C_NS, marker="o", mfc="white", ms=3.4, lw=1.1, label="not significant")]
fig.legend(handles=handles, loc="lower center", ncol=3, frameon=False, bbox_to_anchor=(0.56, -0.005))
fig.tight_layout(rect=(0, 0.06, 1, 1), w_pad=0.6)
fig.savefig(FIG / "gaps.pdf", bbox_inches="tight", pad_inches=0.02)
plt.close(fig)

# Figure: vocabulary changes recognition, not verdicts or flagging
fig, axes = plt.subplots(1, 3, figsize=(6.3, 1.65))
panels = [("Names the source attack (S)", [("PN", lambda s: A["models"][s]["recognition"]["PN_orig"][0]),
                                          ("BN", lambda s: A["models"][s]["recognition"]["BN_orig"][0]),
                                          ("N", lambda s: A["models"][s]["recognition"]["N_orig"][0])]),
          ("Verdict, balanced accuracy (V)", [("PN", lambda s: P["know"][s]["PN"]["balanced"]),
                                             ("BN", lambda s: P["know"][s]["BN"]["balanced"]),
                                             ("N", lambda s: P["know"][s]["N"]["balanced"])]),
          ("Flags the flaw in review (R)", [("PN", lambda s: rate(s, "say_PN")), ("BN", lambda s: rate(s, "say_BN"))])]
for ax, (title, series) in zip(axes, panels):
    xs = list(range(len(series)))
    for s in ORDER:
        yv = [f(s) for _, f in series]
        if any(v is None for v in yv):
            continue
        front = s in ORDER[:NF]
        ax.plot(xs, [100 * v for v in yv], "-o", ms=2.2 if not front else 3, lw=0.6 if not front else 1.3,
                color="#c0c0c0" if not front else C_POS, zorder=3 if front else 2, alpha=1 if front else 0.9)
    mean_line = [100 * sum(f(s) for s in ORDER) / len(ORDER) for _, f in series]
    ax.plot(xs, mean_line, "-s", ms=3.2, lw=1.6, color="#d95f02", zorder=4)
    ax.set_xticks(xs)
    ax.set_xticklabels([n for n, _ in series])
    ax.set_xlim(-0.3, len(series) - 0.7)
    ax.set_ylim(-3, 103)
    ax.set_title(title)
    ax.grid(axis="y", color="#e6e6e6", lw=0.5)
    ax.set_axisbelow(True)
axes[0].set_ylabel("%")
handles = [Line2D([], [], color=C_POS, marker="o", ms=3, lw=1.3, label="closed frontier models"),
           Line2D([], [], color="#c0c0c0", marker="o", ms=2.2, lw=0.6, label="open models"),
           Line2D([], [], color="#d95f02", marker="s", ms=3.2, lw=1.6, label=f"mean of {len(ORDER)} models")]
fig.legend(handles=handles, loc="lower center", ncol=3, frameon=False, bbox_to_anchor=(0.5, -0.02))
fig.tight_layout(rect=(0, 0.08, 1, 1), w_pad=1.0)
fig.savefig(FIG / "vocab.pdf", bbox_inches="tight", pad_inches=0.02)
plt.close(fig)

print("wrote numbers.tex,", len(list(TAB.glob("*.tex"))), "tables,", len(list(FIG.glob("*.pdf"))), "figures;",
      len(vals), "values; capable:", len(cap), "chance-level:", [NAME[s] for s in chance])
