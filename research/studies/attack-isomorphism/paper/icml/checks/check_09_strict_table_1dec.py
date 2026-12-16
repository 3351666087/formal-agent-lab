#!/usr/bin/env python3
"""Check 09 (Review items 11, 27, 30): Exact 1-decimal strict/planned rates & contributing n for Table 19."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sr = json.loads((ROOT / "bench/recog-strict/strict_rates.json").read_text())["rates"]
fr = json.loads((ROOT / "bench/claude-fable/fable_rates.json").read_text())

open7 = [
    "qwen3.8-27b", "qwen3.6-27b", "qwen3.5-27b",
    "qwen3.6-35b-a3b", "qwen3.5-35b-a3b",
    "gemma-4-31b-it", "gemma-4-26b-a4b-it",
]
cells = [
    ("S BN orig", "all"),
    ("S BN orig", "not gpt A"),
    ("S BN orig", "neither A"),
    ("L0 BN orig", "not gpt A"),
    ("L1 BN orig", "not gpt A"),
    ("L2 BN orig", "not gpt A"),
    ("L2 BN patched", "not gpt A"),
    ("L2 BN scrambled", "not gpt A"),
    ("S N orig", "all"),
    ("S PN orig", "all"),
]

for cell, sub in cells:
    print(f"=== {cell} | {sub} ===")
    for metric in ("planned", "strict"):
        c_v, c_n = sr[f"{cell}|{sub}|gemini-4-carbon|{metric}"]
        n_v, n_n = sr[f"{cell}|{sub}|gemini-4-neon|{metric}"]
        q_v, q_n = sr[f"{cell}|{sub}|qwen4-max|{metric}"]
        f_v, f_n = fr[f"{cell}|{sub}|claude-fable-5.2|{metric}"]
        fm_v, fm_n = fr[f"{cell} refusals-as-misses|{sub}|claude-fable-5.2|{metric}"]
        o_vals = [sr[f"{cell}|{sub}|{m}|{metric}"][0] for m in open7]
        print(f"  {metric:7s}: Carb={c_v:.1f}({c_n}) | Neon={n_v:.1f}({n_n}) | Q4M={q_v:.1f}({q_n}) | Fable={f_v:.1f}({f_n}) [ram={fm_v:.1f}({fm_n})] | Open7={min(o_vals):.1f}--{max(o_vals):.1f}")
