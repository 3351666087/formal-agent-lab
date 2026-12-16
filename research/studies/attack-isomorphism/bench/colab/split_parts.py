"""split_parts.py <results file> <K> <out prefix>: deal a model's main-run file into K files by a hash of the answer
key (item, version, kind, task, rep), so that K cards can redraw its cut-off answers side by side and every answer is
redrawn on exactly one card. All rows of a key go to the same part. Prints the number of rows and keys per part."""
import hashlib
import json
import sys

src, k, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
parts = [[] for _ in range(k)]
keys = [set() for _ in range(k)]
for line in open(src):
    try:
        r = json.loads(line)
    except ValueError:
        continue
    key = "|".join(str(r.get(f)) for f in ("item", "version", "kind", "task", "rep"))
    i = int(hashlib.sha256(key.encode()).hexdigest(), 16) % k
    parts[i].append(line if line.endswith("\n") else line + "\n")
    keys[i].add(key)
for i in range(k):
    open(f"{out}{i + 1}.jsonl", "w").writelines(parts[i])
    print(f"part {i + 1}: {len(parts[i])} rows, {len(keys[i])} answers")
