"""Watch the open batch jobs; cancel a job once it has answered some calls and its count has stopped rising; collect
every job that ends. Jobs that have answered nothing are left alone.

Added 2026-12-03 ~15:50 Beijing on the user's word ("停涨就取消收回"). On the second trial account, the large global jobs
started at 15:39-15:40 and two of them answered a first wave within minutes (Carbon on vocal-lead 365, Neon on
e-glazing 284; both collected at 15:58). At the same moment the account's unused third project was suspended. A batch
job keeps its answers until it ends, and a suspended project's jobs and bucket can no longer be read, so a job is
cancelled once its wave is over and collected at once. Each job is cancelled once and never resubmitted here; the user
decides on resubmission (16:05: "再交两个").

  python bench_harvest.py              # every open job in BATCH_JOBS, until none is open
  python bench_harvest.py JOB_ID ...   # only these (the last part of the job name)

Run by bench/router_harvest2.sh, which pauses bench/router_batch2.sh meanwhile (two collects at once would append the
same answers twice); this script also writes the progress file the live page reads.

Since 2026-12-03 ~16:40 Beijing (user: "自动再交，那种卡了好久的僵尸任务停一下"):
- a job that has answered nothing ZOMBIE minutes after it started is cancelled too (nothing finished, nothing billed);
- after a model's jobs end and are collected, everything of that model that no open job holds is resubmitted as ONE new
  job (`bench_batch.submit --split`, so in the VERTEX_BATCH_TARGETS project). Waves so far came only within minutes of
  a job starting (15:39, 16:29), never later, so a fresh job has a chance and a long-idle one has hardly any.
- a model is not resubmitted while one of its jobs is being cancelled, so a cancelled job's calls go out together with
  the rest; at start, each model's free calls go out once (the Neon wave collected at 16:37 freed 1,180).
- churn stays low: at most one new job per model per MIN_GAP, so about one creation and one cancellation per model per
  40 minutes. The first trial account was suspended after ~400 job creations and cancellations in a day.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bench_batch as B  # noqa: E402
from bench_env import load_env  # noqa: E402

FLAT = 4 * 60  # cancel once a job that has answered something has not moved for this long
ZOMBIE = 40 * 60  # cancel a job that has answered nothing this long after it started
MIN_GAP = 15 * 60  # at most one new job per model in this time
GAP = 60


def main() -> int:
    env = load_env()
    only = set(sys.argv[1:])
    last, changed, asked, made = {}, {}, set(), {}
    owe = set(B.SUBMIT_MODELS) if not only else set()  # models whose free calls should go out as a new job
    while True:
        try:
            recs = [r for r in B.progress(env) if not only or r["job"] in only]
        except Exception as e:  # noqa: BLE001 - a passing API or network error: try again next pass
            print(time.strftime("%H:%M"), "progress failed:", type(e).__name__, str(e)[:200], flush=True)
            time.sleep(GAP)
            continue
        if not recs and not owe:
            break
        names = {j["job"].rsplit("/", 1)[1]: j["job"] for j in json.loads(B.JOBS.read_text())}
        ended, held_back = set(), set()
        for r in recs:
            jid, n, now = r["job"], r["ok"] + r["failed"], time.time()
            if last.get(jid) != n:
                last[jid], changed[jid] = n, now
            flat = now - changed[jid]
            idle = now - (r["started"] or r["created"])
            if "JOB_STATE_" + r["state"] in B.END_STATES:
                ended.add(r["subject"])
                continue
            if jid in asked or r["state"] == "CANCELLING":
                held_back.add(r["subject"])  # its calls come free once it ends: resubmit them with the rest
                continue
            if n and flat >= FLAT or not n and idle >= ZOMBIE:
                why = f"flat {flat / 60:.0f} min at {n}" if n else f"nothing in {idle / 60:.0f} min"
                print(time.strftime("%H:%M"), jid, why + ": cancelling", flush=True)
                try:
                    B.cancel(env, names[jid])
                    asked.add(jid)
                    held_back.add(r["subject"])
                except Exception as e:  # noqa: BLE001 - tried again next pass
                    print("cancel failed", jid, e, flush=True)
        if ended:
            try:
                B.collect(env)
                owe |= ended
            except Exception as e:  # noqa: BLE001 - collect is resumable; try again next pass
                print(time.strftime("%H:%M"), "collect failed:", type(e).__name__, str(e)[:200], flush=True)
        for subj in sorted(owe - held_back):  # what no open job holds goes out as ONE new job
            if time.time() - made.get(subj, 0) < MIN_GAP:
                continue
            B.SUBJECT = subj
            try:
                if B.submit(env, split=True):  # "nothing to submit" does not count as a new job
                    made[subj] = time.time()
                owe.discard(subj)
            except Exception as e:  # noqa: BLE001 - submitted on a later pass
                print(time.strftime("%H:%M"), "resubmit failed for", subj, type(e).__name__, str(e)[:200], flush=True)
        time.sleep(GAP)
    print(time.strftime("%H:%M"), "no open jobs left", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
