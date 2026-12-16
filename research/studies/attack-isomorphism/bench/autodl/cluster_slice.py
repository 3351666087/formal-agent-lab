"""cluster_slice.py <model> <number of rows | all> <tag> [--end-pass] [--dry]
Runs inside the cluster's runner pod, in /models/essence, with ISOFLAW_BLOCK=essence. Hands rows of a model's redraw
queue to a rented card (bench/analysis-plan.md, note of 2026-12-07 on sharing the redraw).

The model's running pass works through bench_extend.todo() in order, so the rows at the end are the ones it would
reach last. With a number, the script takes that many rows from the end of the queue, last first, so that card and
cluster work on the queue from its two ends; without --end-pass at least 60 rows stay at the head, where the pass's
draws in flight are.
With "all" it takes every row that is left. It appends one line per row to bench/extend-log.jsonl that marks the row
as settled here ({"key": ..., "final": true, "moved": <tag>}); todo() leaves out rows marked final, so a pass that
starts after this no longer has them. The lines go in with one write from this pod, the pod whose passes write the
same file.

The running pass still has the rows in its list. --end-pass ends it once the lines are in: bench/cluster_run.py then
starts the model's next pass on what is left (it starts at most three), or, when nothing is left, scales the model's
long-context servers to zero. The draws in flight are lost. A row of the slice that the pass settled between the
reading of the queue and its end stays with the cluster and is left out of the slice. Without --end-pass the pass
must be ended before it reaches the rows taken. "all" needs --end-pass.

The slice is written to handoff/<model>-slice-<tag>.jsonl for the card. Nothing else is touched.
"""
import hashlib
import json
import os
import signal
import sys
import time

import bench_extend as X

s, k, tag = sys.argv[1], sys.argv[2], sys.argv[3]
dry, end = "--dry" in sys.argv, "--end-pass" in sys.argv
res = X.HERE / "bench" / f"results-{s}.jsonl"


def passes():
    """Process ids of the model's running redraw passes."""
    out = []
    for d in os.listdir("/proc"):
        if d.isdigit() and int(d) != os.getpid():
            try:
                c = open(f"/proc/{d}/cmdline", "rb").read().replace(b"\0", b" ").decode(errors="replace")
            except OSError:
                continue
            if f"bench_extend.py --subject {s} --workers" in c:
                out.append(int(d))
    return out


rows = X.todo(s)
keys = [[r[x] for x in X.KEY] for r in rows]
print(f"{s}: {len(rows)} rows still to redraw on the cluster; running passes: {passes()}")
if k == "all":
    if not end:
        sys.exit("refused: all the rows can move only with --end-pass")
    take, tk = rows, keys
else:
    k = int(k)
    if k < 1 or k > len(rows) or (not end and len(rows) - k < 60):  # with --end-pass no draw in flight needs the room
        sys.exit(f"refused: {k} of {len(rows)} would leave fewer than 60 rows at the head of the queue")
    take, tk = rows[-k:][::-1], keys[-k:][::-1]
    print("the cluster keeps", len(rows) - k, "rows; its queue then ends with", keys[-k - 1][1:])
if not take:
    sys.exit("nothing to hand over")
print("first row of the slice:", tk[0][1:], "| last:", tk[-1][1:])
if dry:
    sys.exit(0)
os.makedirs("handoff", exist_ok=True)
p = f"handoff/{s}-slice-{tag}.jsonl"
if os.path.exists(p):
    sys.exit(f"refused: {p} exists")
blob = "".join(json.dumps({"key": key, "final": True, "moved": tag}) + "\n" for key in tk).encode()
fd = os.open(str(X.LOG), os.O_WRONLY | os.O_APPEND)
n = os.write(fd, blob)
os.close(fd)
assert n == len(blob), (n, len(blob))
print("marked in the log:", len(tk))
if end:
    pids = passes()
    for pid in pids:
        os.kill(pid, signal.SIGTERM)
    t0 = time.time()
    while passes() and time.time() - t0 < 120:
        time.sleep(1)
    print("ended passes:", pids, "| still running:", passes())
    # rows of the slice that the pass settled itself before it ended: redrawn (an "extended" row) or given up on
    mine = {tuple(key) for key in tk}
    settled = set()
    for line in open(res):
        try:
            r = json.loads(line)
        except ValueError:
            continue
        if r.get("ok") and r.get("extended"):
            key = tuple(r[x] for x in X.KEY)
            if key in mine:
                settled.add(key)
    for line in open(X.LOG):
        x = json.loads(line)
        if x.get("final") and "moved" not in x and tuple(x["key"]) in mine:
            settled.add(tuple(x["key"]))
    take = [r for r, key in zip(take, tk) if tuple(key) not in settled]
    print("settled by the cluster's pass before it ended and left out of the slice:", len(settled))
with open(p, "w") as f:
    for r in take:
        f.write(json.dumps(r, ensure_ascii=False) + "\n")
print("slice", p, "rows", len(take), "bytes", os.path.getsize(p), "sha256", hashlib.sha256(open(p, "rb").read()).hexdigest())
print("rows still to redraw on the cluster now:", len(X.todo(s)))
