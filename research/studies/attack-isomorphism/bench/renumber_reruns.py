"""One-off, 2026-12-02: rerun answers of thinking models that were written onto the rep number of an earlier answer.

For about ten minutes the runner reran thinking models (to store their thinking text) under the same rep numbers as
their earlier answers, so the new answer would have replaced the earlier one in the analysis (the last ok row wins).
Both are kept: each such new answer moves to the next free rep number of its cell (3, 4, ...), as bench_run.jobs_for
now assigns them. Answers redrawn past the token cap ("extended", bench_extend.py) replace by design and are left alone.
A backup of each changed file is kept next to it (results*.jsonl.bak-<time>, outside the results*.jsonl glob).

  python bench/renumber_reruns.py --dry bench/results.jsonl
  python bench/renumber_reruns.py bench/results.jsonl
"""
import json
import os
import sys
import time
from collections import defaultdict
from pathlib import Path

args = [a for a in sys.argv[1:] if a != "--dry"]
dry = "--dry" in sys.argv
for path in map(Path, args):
    lines = path.read_text().splitlines()
    rows = []
    for line in lines:
        try:
            rows.append(json.loads(line))
        except ValueError:
            rows.append(None)
    used = defaultdict(set)      # cell -> rep numbers in use
    first_plain = {}             # key -> index of its first ok answer without thinking text
    for n, r in enumerate(rows):
        if r is None or "rep" not in r:
            continue
        cell = (r["subject"], r["item"], r["version"], r["kind"], r["task"])
        used[cell].add(r["rep"])
        if r.get("ok") and "reasoning" not in r:
            first_plain.setdefault((*cell, r["rep"]), n)
    moved = defaultdict(int)
    for n, r in enumerate(rows):
        if r is None or not r.get("ok") or "reasoning" not in r or r.get("extended"):
            continue
        cell = (r["subject"], r["item"], r["version"], r["kind"], r["task"])
        k = (*cell, r["rep"])
        if k in first_plain and first_plain[k] < n:
            new = max(used[cell] | {2}) + 1
            used[cell].add(new)
            r["renumbered_from"] = r["rep"]
            r["rep"] = new
            lines[n] = json.dumps(r, ensure_ascii=False)
            moved[r["subject"]] += 1
    print(path, "answers moved to new rep numbers:", dict(moved) or 0)
    if moved and not dry:
        bak = path.with_name(path.name + time.strftime(".bak-%Y%m%d-%H%M%S"))
        bak.write_text(path.read_text())
        tmp = path.with_name(path.name + ".tmp")
        tmp.write_text("".join(line + "\n" for line in lines))
        os.replace(tmp, path)
        print("  written; backup", bak.name)
