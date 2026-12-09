"""Gemini 4 Carbon through Vertex AI batch prediction (the trial project's online endpoint is throttled).

Batch jobs do not use the online shared capacity and cost half. Runs on the home router (no gcloud): the token
comes from the trial account's ADC file (ISOFLAW_ADC), storage and jobs are driven through the REST APIs.

  python bench_batch.py --submit      # missing Gemini calls -> gs://<bucket>/runs/<ts>/input.jsonl -> batch job
  python bench_batch.py --collect     # finished jobs -> append answers to bench/results.jsonl (resumable)
  python bench_batch.py --status
  python bench_batch.py --cancel projects/<p>/locations/<loc>/batchPredictionJobs/<id>
  python bench_batch.py --cycle       # one pass of the cancel-and-resubmit cycle (bench/router_batch_cycle.sh, every 5 min)
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.parse
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bench_run as BR  # noqa: E402
from bench_env import load_env  # noqa: E402
from bench_items import cells, prompt  # noqa: E402

SUBJECT = "gemini-4-carbon"  # overridden by --subject
# env BATCH_JOBS names the job list relative to this folder. The second trial account (2026-12-03 afternoon) keeps its
# own (bench/batch-jobs-trial2.json): the first account's ~65 open jobs sit on its suspended project and can never be
# read again, so they must not hold back calls.
JOBS = HERE / os.environ.get("BATCH_JOBS", "bench/batch-jobs.json")
GEN = {"maxOutputTokens": 65536}
# Where new batch jobs go. Google's global pool for Gemini 4 is saturated; on 2026-12-02 two-request test jobs
# finished within 23 minutes on the US multi-region endpoint (Neon and Carbon alike) while the global Neon job had
# done 0 of 3,735 in 4.5 hours, and the EU ones were still running after 42 minutes. Non-global Gemini prices are
# about 10% higher. The user chose to move Neon to "us" ("改到 us"). By the evening the global Carbon job had been
# stuck at 699 of 3,726 for 16 hours and the us Neon job showed 0 of 3,735 after 3 hours, so on the user's choice
# ("Split both") each model's calls are split between the us and eu multi-regions, which Google says have separate
# capacity pools: whichever has room makes progress. Google advises few large jobs (fixed overhead dominates jobs under
# 1,000 requests and there is no penalty for size), so a model is split only into parts of at least 1,000 calls, and
# global was left out (both models stalled there all day). At 23:00 the four us/eu jobs had run 4 hours with nothing
# done, so on the user's suggestion ("三等分") global is back as a third pool. A free countTokens probe of 41 single
# regions at that time: none serves either model (404/400/501); only global, us and eu do. More parts than pools would
# not help (Google: more queued jobs do not run faster, they only take longer in total). A job's location is read from
# its name, so jobs already submitted keep working.
# Every job so far did all its work in a first wave right after it started, then stalled: the morning's global Carbon
# job answered 699 calls between 02:19 and 02:29 UTC (spread evenly over its input file), then nothing for 16 hours;
# the global Carbon job started at 15:17 UTC answered 103 of 1,009 within half an hour, then stayed at 103. A job seems
# to get the capacity that is free when it starts, then starve. On the user's design ("停掉us和eu，全走global ... 只要有回复
# 就马上停掉然后发下一轮工单，不回复一小时后停掉再发工单", 2026-12-03 00:00 Beijing), cycle() cancels a job once its count
# has stopped rising for WAVE_QUIET (a cancelled job returns what it finished and is billed only for that), or once it
# has done nothing for IDLE_LIMIT after it was created, then collects and resubmits the rest at the same location.
# Carbon goes to global only (its us and eu jobs did 0 in 9 hours); Neon has done nothing anywhere, so it keeps all three.
# 2026-12-03 09:30 Beijing (user: "Move both to global"): in ~23 hours of jobs of every size, Neon never finished a call on
# us or eu, and everything either model ever finished came from global (Neon's first burst: a 98-call global job went
# 0 -> 86 between 08:55 and 09:13). Both models now go to global only, in small jobs.
LOCATIONS = {"gemini-4-neon": ["global"], "gemini-4-carbon": ["global"]}
SUBMIT_MODELS = tuple(LOCATIONS)  # the models bench_harvest.py resubmits
MIN_PART = 1000
MAX_JOBS = 20000  # per model; the cycle submits new jobs each time some are cancelled (Google allows 60 submissions/min)
# Neon has never finished a single call in a large job: 0 in ~14 hours of jobs of 1,245-3,735 calls on global, us and eu
# (2026-12-02). Its only batch success was a 2-call test job on us, done in 23 minutes. If a job only gets what capacity
# happens to be free, small jobs may fit where large ones do not. On the user's choice ("Use small jobs", 2026-12-03
# 00:15 Beijing) Neon goes out in jobs of at most MAX_PART calls, dealt round-robin over its locations. Cost is per
# finished call, so this costs nothing extra.
MAX_PART = {"gemini-4-neon": 100, "gemini-4-carbon": 100}  # Carbon too since 2026-12-03 09:30 (see LOCATIONS)
SUBMIT_GAP = 1.2  # seconds between job creations: Google allows 60 job submissions per minute per location
PROGRESS = HERE / "bench" / "batch-progress.json"  # per open job: last count seen and when it last changed (epoch s)
WAVE_QUIET = 15 * 60
# Every burst so far came within ~10 minutes of a job's creation (Carbon 206 at +5 min, Neon 86 at +5 min, the first
# 699 within 10 minutes); later answers were 1-6 per job (19 in all overnight). So since 2026-12-03 ~10:30 Beijing (user:
# "Do both") a job with nothing done is replaced after 20 minutes instead of 60, and at most a quarter of a model's
# open jobs are replaced per pass, so new jobs start at many different moments instead of all at once.
IDLE_LIMIT = 20 * 60
STAGGER = 4
# Direct (online) answers are written by bench_gemini_online.py to their own file; results.lock serialises the two
# writers so that answer numbers (rep) never collide.
ONLINE = HERE / "bench" / "results-gemini-online.jsonl"
LOCK = HERE / "bench" / "results.lock"


def api_base(loc):
    return "https://aiplatform.googleapis.com" if loc == "global" else f"https://aiplatform.{loc}.rep.googleapis.com"


def job_loc(job):
    """projects/<p>/locations/<loc>/batchPredictionJobs/<id> -> <loc>"""
    return job.split("/locations/", 1)[1].split("/", 1)[0]


def env_project(env):
    return env["VERTEX_TRIAL_PROJECT"]


def bucket(env):
    return env["VERTEX_TRIAL_BUCKET"]  # set in the env file (.env here, the secrets file on the router)


def hdr(env, ctype="application/json"):
    return {"Authorization": f"Bearer {BR.trial_token()}", "x-goog-user-project": env_project(env), "Content-Type": ctype}


def gcs_list(env, prefix, bkt=None):
    import httpx
    bkt = bkt or bucket(env)
    out, tok = [], None
    while True:
        p = {"prefix": prefix, **({"pageToken": tok} if tok else {})}
        r = httpx.get(f"https://storage.googleapis.com/storage/v1/b/{bkt}/o", params=p, headers=hdr(env), timeout=120)
        r.raise_for_status()
        d = r.json()
        out += [o["name"] for o in d.get("items", [])]
        tok = d.get("nextPageToken")
        if not tok:
            return out


def gcs_get(env, name, bkt=None):
    import httpx
    r = httpx.get(f"https://storage.googleapis.com/storage/v1/b/{bkt or bucket(env)}/o/{urllib.parse.quote(name, safe='')}",
                  params={"alt": "media"}, headers=hdr(env), timeout=600)
    r.raise_for_status()
    return r.content


def done_counts():
    """Answers per (prompt hash, cell) for SUBJECT, batch and direct ones."""
    from collections import Counter
    c = Counter()
    for f in (BR.OUT, ONLINE):
        if not f.exists():
            continue
        for line in open(f):
            try:
                r = json.loads(line)
            except json.JSONDecodeError:  # a line still being written
                continue
            if r.get("ok") and r["subject"] == SUBJECT:
                c[r["prompt_sha"], r["item"], r["version"], r["kind"], r["task"]] += 1
    return c


class results_lock:
    """Exclusive lock held while answer numbers are worked out and answers appended (batch collect, direct runner)."""
    def __enter__(self):
        import fcntl
        self.fh = open(LOCK, "a")
        fcntl.flock(self.fh, fcntl.LOCK_EX)
        return self

    def __exit__(self, *exc):
        import fcntl
        fcntl.flock(self.fh, fcntl.LOCK_UN)
        self.fh.close()


def deferred_open(subject, hours=3):
    """Calls the Deferred channel (bench_gemini_deferred.py) has open, per prompt hash, so a batch job does not ask them
    again. Only the state file named by env VERTEX_DEFERRED_JOBS (the account whose runner still polls), and only calls
    submitted in the last `hours`: Deferred calls not served within about 2 hours came back cancelled on 2026-12-03."""
    from collections import Counter
    c = Counter()
    f = HERE / os.environ.get("VERTEX_DEFERRED_JOBS", "bench/deferred-jobs.json")
    if f.exists():
        for j in json.loads(f.read_text()):
            if j["subject"] == subject and j["status"] in ("queued", "in_progress") and time.time() - j["submitted"] < hours * 3600:
                c[j["sha"]] += 1
    return c


def targets(env):
    """env VERTEX_BATCH_TARGETS: "project:bucket,project:bucket". The second trial account (user, 2026-12-03 afternoon:
    "直接global交两个大任务就好了，两个项目都交一下") sends each model's missing calls as ONE large global job per project,
    the calls dealt alternately so the two jobs hold different calls. Few large jobs and no cancel-and-resubmit cycle:
    the first account's ~400 job creations and cancellations in a day may have been why its project was suspended.
    Since 2026-12-03 ~17:15 Beijing an entry may name a location, "project:bucket:location" (default global): with
    global stalled again, the user said "上US/EU", so vocal-lead's calls are dealt over its global, us and eu pools (Google
    says each multi-region has its own capacity; global gave both of this afternoon's waves, so it stays as one of three).
    One bucket serves every location, as on the first account."""
    out = []
    for x in env.get("VERTEX_BATCH_TARGETS", "").split(","):
        f = x.strip().split(":")
        if len(f) >= 2:
            out.append((f[0], f[1], f[2] if len(f) > 2 and f[2] else "global"))
    return out


def submit(env, limit=0, locs=None, min_part=MIN_PART, split=False, dry=False, only=None):
    """Submit every missing call that is not already in an open job. Calls are ordered so that each cell's first
    missing answer comes before any cell's second (and the second before any third): whatever a model gets done covers
    as many cells as possible. MAX_PART models get many small jobs (the earliest jobs hold the first answers); others
    get one job per location in `locs`, of at least `min_part` calls each. Returns the number of calls submitted."""
    import httpx
    from collections import Counter
    jobs = json.loads(JOBS.read_text()) if JOBS.exists() else []
    if sum(j.get("subject", "gemini-4-carbon") == SUBJECT for j in jobs) >= MAX_JOBS:
        print("resubmission limit reached for", SUBJECT)
        return 0
    # calls already in open jobs: jobs since 2026-12-03 record a count per prompt ("calls"); older ones only the set of
    # prompts ("shas"), so those prompts are left alone until the job is collected
    pending, blocked = Counter(), set()
    pending.update(deferred_open(SUBJECT))
    for j in jobs:
        if not j.get("collected") and j.get("subject", "gemini-4-carbon") == SUBJECT:
            if "calls" in j:
                pending.update(j["calls"])
            else:
                blocked |= set(j["shas"])
    have = done_counts()
    groups = {}  # prompt hash -> (prompt, cells with that prompt; 23 cells share a prompt with another cell)
    for (i, v, k, t) in cells():
        p = prompt(i, v, t, k)
        groups.setdefault(BR.sha(p), (p, []))[1].append((i, v, k, t))
    todo = []
    for order, (s, (p, cs)) in enumerate(groups.items()):
        if s in blocked:
            continue
        held = sum(min(BR.REPS, have.get((s, *c), 0)) for c in cs) + pending[s]
        todo += [(x // len(cs), order, s, p) for x in range(held, BR.REPS * len(cs))]  # (answer number, cell order)
    todo.sort()
    lines = [json.dumps({"request": {"contents": [{"role": "user", "parts": [{"text": p}]}], "generationConfig": GEN}})
             for (_, _, _, p) in todo]
    shas = [s for (_, _, s, _) in todo]
    if limit:
        lines, shas = lines[:limit], shas[:limit]
    if not lines:
        print("nothing to submit")
        return 0
    stamp = time.strftime("%Y%m%d-%H%M%S") + "-" + SUBJECT.split("-")[-1]
    if split:  # one global job per (project, bucket), calls dealt alternately
        tg = [x for x in targets(env) if not only or x[0] == only]  # --only: one job, in that project
        parts = [(f"{stamp}-p{q}-{loc}", loc, p, b, lines[q::len(tg)], shas[q::len(tg)])
                 for q, (p, b, loc) in enumerate(tg)]
    else:
        locs = locs or LOCATIONS.get(SUBJECT, ["global"])
        size = MAX_PART.get(SUBJECT)
        k = -(-len(lines) // size) if size else max(1, min(len(locs), len(lines) // min_part))
        cuts = [len(lines) * q // k for q in range(k + 1)]
        parts = [(f"{stamp}-{q:03d}-{locs[q % len(locs)]}" if k > 1 else stamp, locs[q % len(locs)], env_project(env),
                  bucket(env), lines[a:b], shas[a:b]) for q, (a, b) in enumerate(zip(cuts, cuts[1:]))]
    sent = 0
    for ts, loc, proj, bkt, part, part_shas in parts:
        if not part:
            continue
        if dry:
            print("would submit", len(part), "requests", "for", SUBJECT, "on", loc, "in", proj, "bucket", bkt,
                  f"({len(set(part_shas))} prompts)")
            continue
        name = f"runs/{ts}/input.jsonl"
        r = httpx.post(f"https://storage.googleapis.com/upload/storage/v1/b/{bkt}/o",
                       params={"uploadType": "media", "name": name}, headers=hdr(env, "application/octet-stream"),
                       content=("\n".join(part) + "\n").encode(), timeout=900)
        r.raise_for_status()
        body = {"displayName": f"isoflaw-{ts}", "model": f"publishers/google/models/{SUBJECT}",
                "inputConfig": {"instancesFormat": "jsonl", "gcsSource": {"uris": [f"gs://{bkt}/{name}"]}},
                "outputConfig": {"predictionsFormat": "jsonl", "gcsDestination": {"outputUriPrefix": f"gs://{bkt}/runs/{ts}/out"}}}
        r = httpx.post(f"{api_base(loc)}/v1/projects/{proj}/locations/{loc}/batchPredictionJobs",
                       headers=hdr(env), json=body, timeout=120)
        r.raise_for_status()
        job = r.json()["name"]
        jobs.append({"job": job, "subject": SUBJECT, "ts": ts, "n": len(part), "project": proj, "bucket": bkt,
                     "shas": sorted(set(part_shas)), "calls": dict(Counter(part_shas)), "collected": False})
        JOBS.write_text(json.dumps(jobs, indent=1))
        print("submitted", job, len(part), "requests", "on", loc, "in", proj)
        sent += len(part)
        time.sleep(SUBMIT_GAP)
    return sent


def job_state(env, job):
    import httpx
    r = httpx.get(f"{api_base(job_loc(job))}/v1/{job}", headers=hdr(env), timeout=120)
    r.raise_for_status()
    return r.json()


def cancel(env, job):
    """Ask Google to cancel a batch job; collect() then picks up whatever it finished and marks it collected."""
    import httpx
    r = httpx.post(f"{api_base(job_loc(job))}/v1/{job}:cancel", headers=hdr(env), json={}, timeout=120)
    r.raise_for_status()
    print("cancel requested", job)


END_STATES = ("JOB_STATE_SUCCEEDED", "JOB_STATE_PARTIALLY_SUCCEEDED", "JOB_STATE_FAILED", "JOB_STATE_CANCELLED",
              "JOB_STATE_EXPIRED")


def cancel_open(env, wait_s=1200):
    """Cancel every job not yet collected and wait until all of them have ended (Google returns what a cancelled job
    finished, and collect() then picks it up). Used to re-split the remaining calls over the pools."""
    jobs = [j["job"] for j in (json.loads(JOBS.read_text()) if JOBS.exists() else []) if not j.get("collected")]
    for job in jobs:
        if job_state(env, job).get("state") not in END_STATES:
            cancel(env, job)
    t0 = time.time()
    while time.time() - t0 < wait_s:
        left = [job for job in jobs if job_state(env, job).get("state") not in END_STATES]
        if not left:
            print("all", len(jobs), "open jobs have ended")
            return
        time.sleep(20)
    print("still not ended after", wait_s, "s:", left)


def _epoch(t):
    """RFC 3339 time from the API (UTC, 'Z', optional fraction) -> epoch seconds."""
    import calendar
    return calendar.timegm(time.strptime(t[:19], "%Y-%m-%dT%H:%M:%S")) if t else 0


def cycle(env, now=None):
    """One pass of the cancel-and-resubmit cycle (see LOCATIONS). For each open job: cancel it if its location is no
    longer used for its model, if it has answered some calls and its count has not moved for WAVE_QUIET, or if it has
    answered nothing for IDLE_LIMIT since it was created. Then collect every ended job and resubmit what is missing,
    at the locations of the jobs that ended (one job per location, however few calls)."""
    global SUBJECT
    now = now or time.time()
    jobs = json.loads(JOBS.read_text()) if JOBS.exists() else []
    prog = json.loads(PROGRESS.read_text()) if PROGRESS.exists() else {}
    stop, ended, groups, idle_jobs, open_by_subj = [], [], {}, [], {}
    for j in jobs:
        if j.get("collected"):
            prog.pop(j["job"], None)
            continue
        subj, loc = j.get("subject", "gemini-4-carbon"), job_loc(j["job"])
        st = job_state(env, j["job"])
        state, c = st.get("state"), st.get("completionStats") or {}
        ok, bad = int(c.get("successfulCount", 0)), int(c.get("failedCount", 0))
        n = ok + bad
        p = prog.get(j["job"])
        if p is None:
            p = {"n": n, "changed": now if n else _epoch(st.get("createTime"))}
        elif n != p["n"]:
            p = {"n": n, "changed": now}
        prog[j["job"]] = p
        idle = now - p["changed"]
        g = groups.setdefault((subj.split("-")[-1], loc), {"jobs": 0, "calls": 0, "ok": 0, "flat": 0})
        g["jobs"] += 1; g["calls"] += j["n"]; g["ok"] += ok; g["flat"] = max(g["flat"], idle)
        if n or state in END_STATES:
            print(time.strftime("%H:%M", time.localtime(now)), subj.split("-")[-1], loc, j["job"].rsplit("/", 1)[1],
                  state.replace("JOB_STATE_", ""), f"done {ok}/{j['n']}" + (f" failed {bad}" if bad else ""),
                  f"flat {idle / 60:.0f} min")
        # a job at a location no longer used, or larger than its model's MAX_PART, is replaced at once unless it is in
        # the middle of a burst (then it goes once its count has stopped rising, like any other job)
        misplaced = loc not in LOCATIONS.get(subj, ["global"]) or j["n"] > MAX_PART.get(subj, j["n"])
        if state in END_STATES:
            ended.append(j)
        elif state == "JOB_STATE_CANCELLING":
            pass
        elif n and idle >= WAVE_QUIET or misplaced and (n == 0 or idle >= WAVE_QUIET):
            stop.append(j)
        elif not n and idle >= IDLE_LIMIT:
            idle_jobs.append((idle, j))
        open_by_subj[subj] = open_by_subj.get(subj, 0) + 1
    # empty jobs past IDLE_LIMIT: the longest-idle first, at most a quarter of the model's open jobs per pass
    taken = {}
    for idle, j in sorted(idle_jobs, key=lambda x: -x[0]):
        subj = j.get("subject", "gemini-4-carbon")
        if taken.get(subj, 0) < max(1, -(-open_by_subj.get(subj, 0) // STAGGER)):
            stop.append(j)
            taken[subj] = taken.get(subj, 0) + 1
    PROGRESS.write_text(json.dumps(prog, indent=1))
    for (subj, loc), g in sorted(groups.items()):
        print(time.strftime("%H:%M", time.localtime(now)), subj, loc, f"{g['jobs']} open jobs, done {g['ok']}/{g['calls']},",
              f"longest flat {g['flat'] / 60:.0f} min")
    for j in stop:
        try:
            cancel(env, j["job"])
        except Exception as e:  # noqa: BLE001 - next pass tries again
            print("cancel failed", j["job"], e)
    t0 = time.time()
    while stop and time.time() - t0 < 900:
        time.sleep(20)
        stop = [j for j in stop if job_state(env, j["job"]).get("state") not in END_STATES]
    if stop:
        print("still cancelling, collected next pass:", [j["job"].rsplit("/", 1)[1] for j in stop])
    was_open = {j["job"] for j in jobs if not j.get("collected")}
    collect(env)
    jobs = json.loads(JOBS.read_text())
    # resubmit at the locations of the jobs collected in this pass (a location no longer used maps to the model's first)
    # (small-job models go round-robin over all their locations)
    for subj, allowed in LOCATIONS.items():
        SUBJECT = subj
        locs = [job_loc(j["job"]) for j in jobs if j["job"] in was_open and j.get("collected") and j.get("subject") == subj]
        locs = list(dict.fromkeys(x if x in allowed else allowed[0] for x in locs))
        try:
            submit(env, locs=locs, min_part=1) if locs and subj not in MAX_PART else submit(env)
        except Exception as e:  # noqa: BLE001 - what was not submitted is submitted next pass
            print("submit stopped for", subj, e)


def register(path):
    """Add a job submitted elsewhere (its batch-jobs.json entry, as JSON) to this machine's job list, so collect()
    picks it up and submit() counts its calls as pending. Used once on 2026-12-02: Neon's "us" job was submitted
    from the Mac while the router was unreachable."""
    jobs = json.loads(JOBS.read_text()) if JOBS.exists() else []
    new = json.loads(Path(path).read_text())
    if new["job"] in {j["job"] for j in jobs}:
        print("already registered", new["job"])
        return
    jobs.append(new)
    JOBS.write_text(json.dumps(jobs, indent=1))
    print("registered", new["job"], new["n"], "requests")


def collect(env):
    jobs = json.loads(JOBS.read_text()) if JOBS.exists() else []
    # 23 of the 1,245 cells have a prompt identical to another cell's; answers to such a prompt fill those cells in turn
    # (before 2026-12-02 evening they all went to one of them, and the other cell was resubmitted again and again)
    by_sha = {}
    for (i, v, k, t) in cells():
        by_sha.setdefault(BR.sha(prompt(i, v, t, k)), []).append((i, v, k, t))
    global SUBJECT
    for j in jobs:
        if j.get("collected"):
            continue
        SUBJECT = j.get("subject", "gemini-4-carbon")
        st = job_state(env, j["job"])
        state = st.get("state")
        if state not in END_STATES:
            continue
        print(j["job"].rsplit("/", 1)[1], state, st.get("completionStats", {}))
        bkt = j.get("bucket")
        out_lines = [line for name in gcs_list(env, f"runs/{j['ts']}/out", bkt) if name.endswith(".jsonl")
                     for line in gcs_get(env, name, bkt).decode().splitlines() if line.strip()]
        next_rep = {}
        n_ok = n_bad = 0
        with results_lock(), open(BR.OUT, "a") as fh:
            have = done_counts()
            for line in out_lines:
                d = json.loads(line)
                text = d["request"]["contents"][0]["parts"][0]["text"]
                s = BR.sha(text)
                for cell in by_sha.get(s, []):
                    i, v, k, t = cell
                    rep = next_rep.setdefault((s, cell), have.get((s, i, v, k, t), 0))
                    if rep < BR.REPS:
                        break
                else:
                    continue  # unknown prompt, or every cell with it already has its answers
                resp = d.get("response")
                if not resp:
                    n_bad += 1
                    continue
                rec = BR._gemini_parse(resp, time.time(), "vertex-batch")
                rec.pop("latency_ms", None)
                fh.write(json.dumps({"subject": SUBJECT, "item": i, "version": v, "kind": k, "task": t, "rep": rep,
                                     "prompt_sha": s, "params": GEN, "ts": time.strftime("%Y-%m-%dT%H:%M:%S"),
                                     "batch_job": j["job"], **rec}, ensure_ascii=False) + "\n")
                next_rep[(s, cell)] = rep + 1
                n_ok += 1
        j["collected"] = True
        j["collected_ok"], j["collected_failed"] = n_ok, n_bad
        for x in jobs:  # the prompt lists matter only while a job is open; the file is rewritten after every job
            if x.get("collected"):
                x.pop("shas", None)
                x.pop("calls", None)
        JOBS.write_text(json.dumps(jobs, indent=1))
        print(f"collected {n_ok} answers, {n_bad} failed requests")


def progress(env):
    """State and counts of every job not yet collected, printed and written to bench/batch-progress-<file>.json (read by
    the live page through bench/live_summary.py). Read-only: it never cancels or submits."""
    jobs = json.loads(JOBS.read_text()) if JOBS.exists() else []
    out = []
    for j in jobs:
        if j.get("collected"):
            continue
        st = job_state(env, j["job"])
        c = st.get("completionStats") or {}
        rec = {"job": j["job"].rsplit("/", 1)[1], "subject": j["subject"], "project": j.get("project"),
               "loc": job_loc(j["job"]), "n": j["n"],
               "state": st.get("state", "").replace("JOB_STATE_", ""), "ok": int(c.get("successfulCount", 0)),
               "failed": int(c.get("failedCount", 0)), "created": _epoch(st.get("createTime")),
               "started": _epoch(st.get("startTime")), "checked": time.time()}
        out.append(rec)
        print(time.strftime("%H:%M"), rec["subject"].split("-")[-1], (rec["project"] or "")[:10], rec["loc"], rec["job"],
              rec["state"],
              f"done {rec['ok']}/{rec['n']}" + (f" failed {rec['failed']}" if rec["failed"] else ""), flush=True)
    (HERE / "bench" / f"batch-progress-{JOBS.stem}.json").write_text(json.dumps(out, indent=1))
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--submit", action="store_true")
    ap.add_argument("--collect", action="store_true")
    ap.add_argument("--status", action="store_true")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--subject", default="gemini-4-carbon", help="a Gemini model on Vertex (locations: LOCATIONS)")
    ap.add_argument("--cancel", metavar="JOB", help="cancel this batch job (full resource name)")
    ap.add_argument("--register", metavar="FILE", help="add a job submitted elsewhere (one batch-jobs.json entry)")
    ap.add_argument("--cancel-open", action="store_true", help="cancel every job not yet collected and wait until they end")
    ap.add_argument("--locs", help="comma-separated locations for this --submit, instead of LOCATIONS")
    ap.add_argument("--cycle", action="store_true", help="one pass of the cancel-and-resubmit cycle")
    ap.add_argument("--split", action="store_true", help="--submit as one global job per VERTEX_BATCH_TARGETS project")
    ap.add_argument("--dry", action="store_true", help="--submit: only print what would be submitted")
    ap.add_argument("--only", metavar="PROJECT", help="--split: submit only to this VERTEX_BATCH_TARGETS project")
    ap.add_argument("--progress", action="store_true", help="print and save the state of every open job")
    a = ap.parse_args()
    global SUBJECT
    SUBJECT = a.subject
    env = load_env()
    if a.register:
        register(a.register)
    if a.cancel:
        cancel(env, a.cancel)
    if a.cancel_open:
        cancel_open(env)
    if a.cycle:
        cycle(env)
    if a.submit:
        submit(env, a.limit, a.locs.split(",") if a.locs else None, split=a.split, dry=a.dry, only=a.only)
    if a.progress:
        progress(env)
    if a.collect or a.status:
        collect(env) if a.collect else [print(x["job"], job_state(env, x["job"]).get("state")) for x in json.loads(JOBS.read_text())]
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
