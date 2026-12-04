"""Drop the cached scores of the given subjects from bench/scores/*.jsonl, keeping a .bak copy of each changed file.

Scores are keyed by (subject, item, version, kind, task, rep), not by the answer text, so when a subject's answers are
replaced (rerun with other settings) its old scores must go, or the new answers would inherit them.

  python bench/purge_scores.py granite-4.2-8b
"""
import json
import sys
from pathlib import Path

subjects = set(sys.argv[1:])
if not subjects:
    raise SystemExit("name at least one subject")
for f in sorted(Path("bench/scores").glob("*.jsonl")):
    text = f.read_text()
    keep, drop = [], 0
    for line in text.splitlines():
        try:
            x = json.loads(line)
        except ValueError:
            keep.append(line)
            continue
        k, jid = x.get("key"), x.get("id")
        subject = k[0] if isinstance(k, list) and k else (jid.split("|")[0] if isinstance(jid, str) else None)
        if subject in subjects:
            drop += 1
        else:
            keep.append(line)
    if drop:
        f.with_name(f.name + ".bak").write_text(text)
        f.write_text("".join(line + "\n" for line in keep))
    print(f"{f.name}: dropped {drop}, kept {len(keep)}")
