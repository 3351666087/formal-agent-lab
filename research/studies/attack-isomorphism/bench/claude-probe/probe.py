"""Cost and refusal probe for Claude Fable 5.2 on the recognition and scrambling prompts (2026-12-15).

Twelve prompts, three each from: the main open question S (business wording, original), L0 (business, original),
L2 (business, scrambled) and L3 (business, scrambled). Default effort, no fallback model (a fallback would mix another
model's answers into the data), refusals recorded as such. Measures tokens per answer to price a full run.
  ANTHROPIC_API_KEY=... uv run --frozen --with anthropic python bench/claude-probe/probe.py
"""
import json, sys
from pathlib import Path

import anthropic

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import bench_essence as E  # noqa: E402
import bench_items as B  # noqa: E402

MODEL = "claude-fable-5-2"
OUT = Path(__file__).with_name("probe.jsonl")
CLEAN = ["N45_http_smuggling", "N25_arp_spoof", "N33_double_fetch"]

jobs = [("S", i, "BN", "orig", B.prompt(i, "BN", "S", "orig")) for i in CLEAN]
jobs += [("L0", i, "BN", "orig", E.prompt(i, "BN", "L0", "orig")) for i in CLEAN]
cs = E.cells()
for task in ("L2", "L3"):
    picked = [c for c in cs if c[3] == task and c[1] == "BN" and c[2] == "scrambled"][:3]
    jobs += [(task, c[0], c[1], c[2], E.prompt(c[0], c[1], c[3], c[2])) for c in picked]

client = anthropic.Anthropic()
with open(OUT, "a") as fh:
    for task, item, ver, kind, p in jobs:
        with client.messages.stream(model=MODEL, max_tokens=32000, messages=[{"role": "user", "content": p}]) as s:
            m = s.get_final_message()
        text = "".join(b.text for b in m.content if b.type == "text")
        row = {"model": MODEL, "task": task, "item": item, "version": ver, "kind": kind, "stop_reason": m.stop_reason,
               "stop_details": getattr(m, "stop_details", None) and m.stop_details.model_dump(),
               "usage": m.usage.model_dump(), "text": text}
        fh.write(json.dumps(row) + "\n")
        fh.flush()
        print(task, item, m.stop_reason, m.usage.input_tokens, m.usage.output_tokens, len(text), flush=True)
