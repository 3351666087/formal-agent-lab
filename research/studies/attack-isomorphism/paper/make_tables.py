"""Build the paper's tables, figures and number macros from the analysis outputs.

Inputs (copied from the home router after the final scoring pass):
  data/analysis.json     bench_analyze.py: pre-specified measures, H1-H3, judge agreement
  data/paper-stats.json  bench_paper.py: descriptive statistics, robustness checks, exploratory analyses
  data/think-stats.json  bench_think.py: reasoning traces
  data/human-validation.json, data/human-validation-postreview.json  bench_annotate_score.py: the annotator's labels
                         (primary) and the labels after the review of 4 December 2026 (sensitivity analysis only)
  ../bench/annotation/labels-H-20261204-1719.csv, labels-H-postreview-20261204.csv: to count the corrected labels
Outputs: numbers.tex (\\V{model}{key} values used in the prose), tables/*.tex, figures/*.pdf

  python make_tables.py      (needs matplotlib)
Every number in the paper comes from these two files through this script; nothing is typed by hand.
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


HEAD = ["\\begin{tabular}{@{}p{2.3cm}p{4.4cm}p{3.9cm}p{3.4cm}rr@{}}", "\\toprule",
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
