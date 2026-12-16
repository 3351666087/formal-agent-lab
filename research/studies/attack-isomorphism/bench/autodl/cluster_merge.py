"""cluster_merge.py <model> <file with the card's result rows> <file with the card's log lines>
Runs inside the cluster's runner pod, in /models/essence, with ISOFLAW_BLOCK=essence. Brings the answers a rented
card redrew back into the cluster's files, so that the cluster's files are complete again.

From the card's result file it takes the redrawn answers (rows with "extended") of the model and appends them to
bench/results-<model>.jsonl. A row whose answer the cluster settled itself (redrawn there, or given up on there after
its eight draws) is left out and counted: the cluster's outcome stands. From the card's log it appends every line of
the model to bench/extend-log.jsonl. Each file gets one write, from this pod. Safe to repeat: rows and log lines that
are already there are not added twice.
"""
import hashlib
import json
import os
import sys

import bench_extend as X

s, rows_file, log_file = sys.argv[1:4]
res = f"bench/results-{s}.jsonl"


def h(line):
    return hashlib.sha256(line.rstrip("\n").encode()).digest()


card_log = [line.rstrip("\n") for line in open(log_file) if line.strip()]
card_log = [line for line in card_log if json.loads(line)["key"][0] == s]
card_set = set(card_log)
seen = set()          # log lines already in the cluster's log
settled = set()       # keys the cluster settled itself
for line in open(X.LOG):
    line = line.rstrip("\n")
    seen.add(line)
    x = json.loads(line)
    if x.get("final") and "moved" not in x and line not in card_set and x["key"][0] == s:
        settled.add(tuple(x["key"]))
there = set()         # redrawn rows already in the cluster's file
for line in open(res):
    try:
        r = json.loads(line)
    except ValueError:
        continue
    if r.get("ok") and r.get("extended"):
        there.add(h(line))
add, left_out, already, added = [], 0, 0, set()
for line in open(rows_file):
    r = json.loads(line)
    if r.get("subject") != s or not r.get("extended"):
        continue
    key = tuple(r[k] for k in X.KEY)
    if h(line) in there:
        already += 1
    elif key in settled or key in added:
        left_out += 1
    else:
        added.add(key)
        add.append(line if line.endswith("\n") else line + "\n")
logs = [line + "\n" for line in card_log if line not in seen]
for path, lines in ((res, add), (str(X.LOG), logs)):
    if lines:
        blob = "".join(lines).encode()
        fd = os.open(path, os.O_WRONLY | os.O_APPEND)
        n = os.write(fd, blob)
        os.close(fd)
        assert n == len(blob), (path, n, len(blob))
print(f"{s}: redrawn answers added {len(add)}, already there {already}, left out because the cluster settled them "
      f"{left_out}, log lines added {len(logs)}")
print("rows still to redraw on the cluster now:", len(X.todo(s)), "| rows in the cluster's file:", sum(1 for _ in open(res)))
