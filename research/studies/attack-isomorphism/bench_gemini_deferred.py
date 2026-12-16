"""Gemini 4 on the Vertex AI Deferred tier (Interactions API, global only), paid from the trial credit.

Added 2026-12-03 (user: "我肯定想优先走赠金，你去看看"). Vertex's Flex PayGo does not serve Gemini 4; the Deferred tier
does (docs: docs.cloud.google.com/gemini-enterprise-agent-platform/models/deferred-tier): each call is created on its own
(POST .../locations/global/interactions with service_tier "deferred", background, store), queued for background
execution within a 24-hour target, and polled (GET .../interactions/ID). Billed at 50% of Standard PayGo (the batch
price); cancelled queued turns and failed turns are not billed. Limits: 100 interaction creations per minute, up to 500
concurrent generations. A first test (10:33 Beijing) finished a tiny Neon call in about 13 minutes.

  python bench_gemini_deferred.py --submit 20 --subject gemini-4-carbon   # N distinct missing calls, from the back
  python bench_gemini_deferred.py --poll                                  # collect finished ones, print a summary
  python bench_gemini_deferred.py --run --target 16                       # the channel (bench/router_deferred.sh)
First real answer (Carbon, 2026-12-03 10:54): 8 minutes, normal text, ~$0.02. The project's quota
GlobalConcurrentInteractionGenerationsLimitPerProject is 10 (creations beyond it get HTTP 429, not billed).
State: bench/deferred-jobs.json. Answers go to bench/results-gemini-online.jsonl under bench/results.lock (backend
"vertex-deferred"), like the online runner's. Calls come from the back of the breadth-first queue so they do not
overlap the online runner, which works from the front; the batch jobs still hold the same calls, so a call answered
twice is billed twice and the extra answer is dropped.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bench_batch as B  # noqa: E402
import bench_gemini_online as G  # noqa: E402
from bench_env import load_env  # noqa: E402

# env VERTEX_DEFERRED_JOBS names the state file relative to this folder: each Google account keeps its own, because
# one account cannot poll another's calls (the second trial account, 2026-12-03, uses bench/deferred-jobs-trial2.json)
JOBS = HERE / os.environ.get("VERTEX_DEFERRED_JOBS", "bench/deferred-jobs.json")
BACKEND = "vertex-deferred"
OPEN = ("queued", "in_progress")
HALF = {m: (pi / 2, po / 2) for m, (pi, po) in G.PRICE.items()}


def projects(env):
    """The trial project plus the extra projects on the same billing account (env VERTEX_DEFERRED_PROJECTS, comma
    separated; added 2026-12-03 on the user's "Add projects": the concurrency quota of 10 is per project, and the
    billing account takes at most 3 linked projects)."""
    main = B.env_project(env)
    ps = [main] + [p.strip() for p in env.get("VERTEX_DEFERRED_PROJECTS", "").split(",") if p.strip() not in ("", main)]
    # env VERTEX_DEFERRED_EXCLUDE: projects not to use (the trial project was suspended 2026-12-03 ~11:24 Beijing)
    skip = {p.strip() for p in env.get("VERTEX_DEFERRED_EXCLUDE", "").split(",") if p.strip()}
    return [p for p in ps if p not in skip]


def base(env, project=None):
    return f"https://aiplatform.googleapis.com/v1/projects/{project or B.env_project(env)}/locations/global/interactions"


def hdr(env, project=None):
    return {**B.hdr(env), "x-goog-user-project": project or B.env_project(env)}


def load():
    return json.loads(JOBS.read_text()) if JOBS.exists() else []


def save(jobs):
    tmp = JOBS.with_suffix(".tmp")
    tmp.write_text(json.dumps(jobs, indent=0))
    tmp.replace(JOBS)


def other_open(subject, hours=3):
    """Calls still open in another account's state file, so they are not asked twice. Only those submitted in the last
    `hours`: on 2026-12-03 every Deferred call not served within about 2 hours came back cancelled, and nothing polls
    the other file any more."""
    out = set()
    for f in (HERE / "bench").glob("deferred-jobs*.json"):
        if f.resolve() == JOBS.resolve():
            continue
        for j in json.loads(f.read_text()):
            if j["subject"] == subject and j["status"] in OPEN and time.time() - j["submitted"] < hours * 3600:
                out.add(j["sha"])
    return out


def batch_held(subject):
    """Prompts held by open batch jobs in the job list named by env BATCH_JOBS (2026-12-03 afternoon: the second trial
    account sent all missing calls as large batch jobs; Deferred then only keeps the calls it already had open)."""
    f = os.environ.get("BATCH_JOBS")
    if not f or not (HERE / f).exists():
        return set()
    return {s for j in json.loads((HERE / f).read_text()) if not j.get("collected") and j.get("subject") == subject
            for s in j.get("calls") or j.get("shas") or []}


def submit(env, subject, n, project=None, run=None):
    import httpx
    if run is None:
        run = G.Runner(env, subject, 0, 1e9)
        run.rebuild()
    project = project or B.env_project(env)
    jobs = load()
    pending = {j["sha"] for j in jobs if j["subject"] == subject and j["status"] in OPEN} | other_open(subject) \
        | batch_held(subject)
    picks = []
    # env DEFERRED_ORDER=front (2026-12-03 18:2x, user: "好像拿到了9条" after a 10-call probe all finished in 2-4 min):
    # with no direct-call channel running, take the front of the breadth-first queue (cells with no answer first)
    # instead of the back
    order = run.queue if os.environ.get("DEFERRED_ORDER") == "front" else list(reversed(run.queue))
    for s in order:
        if s not in picks and s not in pending:
            picks.append(s)
        if len(picks) == n:
            break
    made = 0
    for s in picks:
        body = {"model": subject, "input": run.groups[s][0], "service_tier": "deferred", "background": True,
                "store": True, "generation_config": {"max_output_tokens": B.GEN["maxOutputTokens"]}}
        try:
            r = httpx.post(base(env, project), headers=hdr(env, project), json=body, timeout=180)
        except Exception as e:  # noqa: BLE001 - transport; the call stays missing and is tried again later
            print("submit transport error:", type(e).__name__, flush=True)
            return made, True
        if r.status_code == 429:  # the project's concurrent-generation quota (10 on 2026-12-03) is full
            return made, True
        if r.status_code != 200:
            print("submit failed:", r.status_code, r.text[:200], flush=True)
            continue
        d = r.json()
        jobs.append({"id": d["id"], "subject": subject, "sha": s, "project": project, "submitted": time.time(),
                     "status": d.get("status")})
        save(jobs)
        made += 1
        time.sleep(0.7)  # 100 creations per minute
    return made, False


def run_loop(env, subjects, target, gap):
    """Keep about `target` calls open: every `gap` seconds collect finished ones, then top up, models taking turns."""
    turn, main = 0, B.env_project(env)
    while True:
        poll(env)
        runs = {}
        for s in subjects:
            runs[s] = G.Runner(env, s, 0, 1e9)
            runs[s].rebuild()
        jobs = load()
        open_n, made_all, notes = 0, 0, []
        for p in projects(env):
            open_p = sum(1 for j in jobs if j["status"] in OPEN and j.get("project", main) == p)
            made, full, zeros = 0, False, 0
            while made < target - open_p and not full and zeros < len(subjects):
                subj = subjects[turn % len(subjects)]
                turn += 1
                k, full = submit(env, subj, min(5, target - open_p - made), p, runs[subj])
                made += k
                zeros = 0 if k else zeros + 1
            notes.append(f"{p[:16]} open {open_p} +{made}{' (full)' if full else ''}")
            open_n += open_p
            made_all += made
        print(f"{time.strftime('%H:%M')} " + " | ".join(notes), flush=True)
        made = made_all
        if not open_n and not made and all(not submit_left(env, s) for s in subjects):
            print("nothing left to do", flush=True)
            return
        time.sleep(gap)


def submit_left(env, subject):
    run = G.Runner(env, subject, 0, 1e9)
    return run.rebuild()


def parse(d, subject, t0):
    text, n_thought = "", 0
    for st in d.get("steps") or []:
        if st.get("type") == "model_output":
            text += "".join(c.get("text", "") for c in st.get("content") or [] if c.get("type") == "text")
        elif st.get("type") == "thought":
            n_thought += 1
    u = d.get("usage") or {}
    status = d.get("status")
    return {"ok": True, "text": text, "model_returned": d.get("model"),
            "finish_reason": "STOP" if status == "completed" else status, "blocked": False,
            "usage": {"prompt_tokens": u.get("total_input_tokens", 0), "output_tokens": u.get("total_output_tokens", 0),
                      "reasoning_tokens": u.get("total_thought_tokens", 0)},
            "reasoning_chars": 0, "reasoning": "", "backend": BACKEND, "deferred_status": status,
            "latency_ms": round((time.time() - t0) * 1000)}


def poll(env):
    import httpx
    jobs = load()
    runs, tally, cost = {}, Counter(), 0.0
    for j in jobs:
        if j["status"] not in OPEN:
            continue
        p = j.get("project")
        try:
            r = httpx.get(f"{base(env, p)}/{j['id']}", headers=hdr(env, p), timeout=60)
        except Exception:  # noqa: BLE001 - try again next poll
            tally["poll transport"] += 1
            continue
        if r.status_code != 200:
            tally[f"poll http {r.status_code}"] += 1
            continue
        d = r.json()
        j["status"] = d.get("status")
        if j["status"] in OPEN:
            continue
        j["ended"] = time.time()
        if j["status"] in ("completed", "incomplete"):
            run = runs.setdefault(j["subject"], G.Runner(env, j["subject"], 0, 1e9))
            rec = parse(d, j["subject"], j["submitted"])
            pi, po = HALF[j["subject"]]
            u = rec["usage"]
            cost += (u["prompt_tokens"] * pi + (u["output_tokens"] + u["reasoning_tokens"]) * po) / 1e6
            j["kept"] = run.write(j["sha"], rec)
        else:
            j["error"] = str(d.get("error") or d)[:300]
        save(jobs)
    for subj in sorted({j["subject"] for j in jobs}):
        js = [j for j in jobs if j["subject"] == subj]
        st = Counter(j["status"] for j in js)
        waits = sorted(round((j["ended"] - j["submitted"]) / 60) for j in js if j.get("ended"))
        print(f"{time.strftime('%H:%M')} {subj}: {dict(st)} | minutes to finish {waits} | kept "
              f"{sum(1 for j in js if j.get('kept'))}", flush=True)
    if tally or cost:
        print(f"  this poll: {dict(tally)} est. ${cost:.2f}", flush=True)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--subject", default="gemini-4-carbon")
    ap.add_argument("--submit", type=int, default=0)
    ap.add_argument("--poll", action="store_true")
    ap.add_argument("--run", action="store_true", help="keep --target calls open over both Gemini 4 models")
    ap.add_argument("--target", type=int, default=16)
    ap.add_argument("--gap", type=int, default=120)
    a = ap.parse_args()
    env = load_env()
    if a.run:
        run_loop(env, ["gemini-4-neon", "gemini-4-carbon"], a.target, a.gap)
        return 0
    if a.submit:
        made, full = submit(env, a.subject, a.submit)
        print(f"{time.strftime('%H:%M:%S')} {a.subject}: submitted {made} deferred calls{' (quota full)' if full else ''}",
              flush=True)
    if a.poll:
        poll(env)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
