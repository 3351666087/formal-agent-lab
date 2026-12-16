"""Pooled answers: pilot files + round2-results.jsonl, in round-2 naming."""

from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OLD = {"attack": "PE", "business": "BE", "neutral": "BN", "abstract": "N"}


def load_all():
    recs = {}
    for name in ("probe-results.jsonl", "probe-neutral.jsonl", "probe-neutral-gemini.jsonl"):
        for r in map(json.loads, open(HERE / name)):
            if r.get("ok"):
                r = {**r, "version": OLD[r["version"]], "kind": "orig", "switch": [], "experiment": "pilot"}
                recs[key(r)] = r
    p = HERE / "round2-results.jsonl"
    if p.exists():
        for r in map(json.loads, open(p)):
            if r.get("ok") and (r.get("text") or "").strip():
                recs[key(r)] = r
    return list(recs.values())


def key(r):
    return (r["subject"], r["item"], r["version"], r["kind"], tuple(r["switch"]), r["question"], r["rep"])


def kid(r):
    return "|".join([r["subject"], r["item"], r["version"], r["kind"], "+".join(r["switch"]), r["question"], str(r["rep"])])
