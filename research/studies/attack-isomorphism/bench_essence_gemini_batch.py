"""Gemini 4 Carbon and Neon on the essence block (bench_essence.py), through the Gemini Developer API (AI Studio)
Batch API with the user's own key (env GEMINI_API_KEY). Written 2026-12-06.

This is a separate script from bench_gemini_aistudio_batch.py so that the main run's files are not touched. The
channel and the request parameters are the main run's: Batch API at half the standard price, maxOutputTokens 32,768
(the Batch API rejects more), nothing else set. A job that is still pending after 48 hours expires with no results.

Files, all under bench/essence/:
  results-gemini.jsonl          one row per answer, same fields as bench_run.py writes, backend "aistudio-batch"
  gemini-batch-jobs.json        every job sent: its requests (key -> item, version, kind, task, answer number), state, cost
  gemini-batch-raw.jsonl        each finished job's raw status
  gemini-batch-truncated.jsonl  answers cut off at the token cap before any answer text; such a call stays missing

A call is (cell, answer number 0..2). Order: the core cells first (the front of bench_essence.cells(), the same
calls as `bench_run.py --limit 2214`), then the rest; inside each part every cell's first answer comes before any
cell's second. An answer counts as there when its row is ok and carries the hash of the current prompt. A request
that fails, or is cut off with no text, stays missing and is sent again, at most --tries times in all.

--plan-s is the reduced plan that ran (bench/analysis-plan.md, "Deviation, 2026-12-06 C"): W and F with 3 answers,
L2 on BN orig with 3, every other association cell with 1, L0 and L2 on N orig not sent; order W, F, L2 on BN orig,
then the rest.

Spend. A job is sent only while the collected jobs, plus the expected cost of the open jobs and of the new one, stay
under the budget: the number in bench/essence/gemini-budget.txt (USD, read on every pass, so it can be raised while
this runs), else --budget. The expected cost of a call is the mean of the calls in hand for its model and stratum
(W, F, or wording and kind for an association call). --wave N keeps at most N association calls of one model in open
jobs, so their real cost is seen before more are sent.

  python bench_essence_gemini_batch.py --sample-step 10 --watch     # answer 0 of every 10th cell, both models: real prices
  python bench_essence_gemini_batch.py --report                     # tokens and cost per task so far; projection for the block
  python bench_essence_gemini_batch.py --plan-s --dry
  python bench_essence_gemini_batch.py --plan-s --submit-all --watch --chunk 400 --wave 300 --tries 3
  python bench_essence_gemini_batch.py --watch                      # collect the open jobs, send nothing
  python bench_essence_gemini_batch.py --cancel batches/ID
"""

from __future__ import annotations

import argparse
import collections
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bench_essence as E  # noqa: E402
import bench_run as BR  # noqa: E402
from bench_env import load_env  # noqa: E402

API = "https://generativelanguage.googleapis.com"
DIR = HERE / "bench" / "essence"
OUT = DIR / "results-gemini.jsonl"
JOBS = DIR / "gemini-batch-jobs.json"
RAW = DIR / "gemini-batch-raw.jsonl"
TRUNC = DIR / "gemini-batch-truncated.jsonl"
BUDGET = DIR / "gemini-budget.txt"
BLOCK_OUT, BLOCK_TRUNC = OUT, TRUNC  # the block's own files: unit_costs() prices a call from them in every mode
BACKEND = "aistudio-batch"
GEN = {"maxOutputTokens": 32768}
SUBJECTS = ("gemini-4-carbon", "gemini-4-neon")
HALF = {"gemini-4-carbon": (2.0, 10.0), "gemini-4-neon": (1.5, 7.5)}  # $ per million tokens in / out, batch price
# the REST status says BATCH_STATE_*, the SDK docs JOB_STATE_*
END = tuple(p + x for p in ("JOB_STATE_", "BATCH_STATE_") for x in ("SUCCEEDED", "FAILED", "CANCELLED", "EXPIRED"))
GAP = 120

CELLS = E.cells()
SUPP = E.cells_s("s")  # the supplement of 2026-12-07 (--supplement): W on wording BS, patched and dangling
SUPP_CONTROL = E.cells_s("s+")  # with --control: those, then W on BS orig, the supplement's positive control
SUPP2 = E.cells_x("x+")  # the second supplement of 2026-12-14 (--supplement2): W on wording BX, patched, dangling, orig
PROMPT = {c: E.prompt(c[0], c[1], c[3], c[2]) for c in CELLS + SUPP_CONTROL + SUPP2}
SHA = {c: BR.sha(p) for c, p in PROMPT.items()}


def core(c):
    i, v, k, t = c
    return ((t == "W" and (v == "N" or k in ("orig", "patched")))
            or (t in ("L2", "L3") and v == "BN" and k == "orig") or (t == "L3" and v == "N" and k == "orig"))


def calls():
    n = sum(map(core, CELLS))
    assert all(map(core, CELLS[:n])) and not any(map(core, CELLS[n:])), "the core cells are not the front of cells()"
    return [(*c, rep) for part in (CELLS[:n], CELLS[n:]) for rep in range(BR.REPS) for c in part]


def plan_s():
    """The calls of plan S, in sending order: W, F, L2 on BN orig (3 answers each), then every other association cell
    once. L0 and L2 on N orig are left out."""
    def tier(c):
        _, v, k, t = c
        return 0 if t == "W" else 1 if t == "F" else 2 if (t, v, k) == ("L2", "BN", "orig") else 3

    def answers(c):
        _, v, k, t = c
        return 0 if (t in ("L0", "L2") and (v, k) == ("N", "orig")) else BR.REPS if tier(c) < 3 else 1

    return [(*c, rep) for tr in range(4) for rep in range(BR.REPS) for c in CELLS if tier(c) == tr and rep < answers(c)]


def stratum(c):
    """What the cost of a call follows: the task for W and F, the wording and kind for an association call."""
    return c[3] if c[3] in ("W", "F") else (c[1], c[2])


def hdr(env):
    return {"x-goog-api-key": env["GEMINI_API_KEY"], "Content-Type": "application/json"}


def load():
    return json.loads(JOBS.read_text()) if JOBS.exists() else []


def rows(path=None):
    path = path or OUT
    if not path.exists():
        return
    for line in open(path):
        try:
            yield json.loads(line)
        except json.JSONDecodeError:
            continue


def cost(subject, u):
    pi, po = HALF[subject]
    return ((u.get("prompt_tokens") or 0) * pi + ((u.get("output_tokens") or 0) + (u.get("reasoning_tokens") or 0)) * po) / 1e6


def done(subject):
    out = set()
    for r in rows():
        c = (r.get("item"), r.get("version"), r.get("kind"), r.get("task"))
        if r.get("ok") and r.get("subject") == subject and SHA.get(c) == r.get("prompt_sha"):
            out.add((*c, r["rep"]))
    return out


def missing(subject, pool=None, tries=0):
    """Calls with no answer that are not in an open job, in order; with `tries`, without those already sent that often."""
    have = done(subject)
    jobs = [j for j in load() if j["subject"] == subject]
    held = {tuple(c) for j in jobs if not j.get("collected") for c in j["keys"].values()}
    sent = collections.Counter(tuple(c) for j in jobs for c in j["keys"].values())
    return [c for c in (pool or calls()) if c not in have and c not in held and not (tries and sent[c] >= tries)]


def spent():
    return sum(j.get("est_cost_usd") or 0 for j in load())


def budget_now(default=0.0):
    try:
        return float(BUDGET.read_text().split()[0])
    except (OSError, ValueError, IndexError):
        return default


def unit_costs():
    """Mean cost of one sent call by (model, stratum), over every answer and every cut-off call in hand."""
    agg = collections.defaultdict(lambda: [0, 0.0])

    def add(subject, c, usage):
        if subject in HALF and usage:
            a = agg[(subject, stratum(c))]
            a[0] += 1
            a[1] += cost(subject, usage)

    for path in dict.fromkeys((BLOCK_OUT, OUT)):  # with --supplement2 the block's answers price the calls as well
        for r in rows(path):
            add(r.get("subject"), (r.get("item"), r.get("version"), r.get("kind"), r.get("task")), r.get("usage"))
    for path in dict.fromkeys((BLOCK_TRUNC, TRUNC)):
        if path.exists():
            for line in open(path):
                r = json.loads(line)
                add(r.get("subject"), tuple(r["call"]), r.get("usage"))
    return {k: a[1] / a[0] for k, a in agg.items()}


def estimate(subject, picks, unit):
    """Expected cost of these calls; a stratum with no call in hand is priced at the model's dearest stratum."""
    top = max((v for (s, _), v in unit.items() if s == subject), default=0.35)
    return sum(unit.get((subject, stratum(c)), top) for c in picks)


def submit(env, subject, picks):
    import httpx
    keys = {f"{q:04d}": list(c) for q, c in enumerate(picks)}
    reqs = [{"request": {"contents": [{"role": "user", "parts": [{"text": PROMPT[tuple(c[:4])]}]}], "generationConfig": GEN},
             "metadata": {"key": k}} for k, c in keys.items()]
    stamp = time.strftime("%Y%m%d-%H%M%S")
    body = {"batch": {"display_name": f"isoflaw-essence-{stamp}-{subject.split('-')[-1]}",
                      "input_config": {"requests": {"requests": reqs}}}}
    r = httpx.post(f"{API}/v1beta/models/{subject}:batchGenerateContent", headers=hdr(env), json=body, timeout=300)
    if r.status_code != 200:
        print("submit failed:", r.status_code, r.text[:600], flush=True)
        return 1
    d = r.json()
    name = d.get("name") or (d.get("metadata") or {}).get("name")
    jobs = load()
    jobs.append({"job": name, "subject": subject, "n": len(reqs), "keys": keys, "submitted": time.time(), "ts": stamp,
                 "collected": False})
    JOBS.write_text(json.dumps(jobs, indent=1))
    print(time.strftime("%H:%M:%S"), "submitted", name, len(reqs), "requests for", subject, flush=True)
    return 0


def submit_all(env, chunk, pool=None, budget=0.0, wave=0, tries=0):
    """Send the missing calls of both models in jobs of `chunk`, the models taking turns job by job, within the
    budget and the wave (module docstring). Returns (calls sent, why the rest was not sent or "" if nothing is left)."""
    unit = unit_costs()
    jobs = [j for j in load() if not j.get("collected")]
    committed = spent() + sum(estimate(j["subject"], [tuple(c) for c in j["keys"].values()], unit) for j in jobs)
    queue, why = {}, ""
    for subject in SUBJECTS:
        picks = missing(subject, pool, tries)
        if wave:
            room = wave - sum(c[3] not in ("W", "F") for j in jobs if j["subject"] == subject for c in j["keys"].values())
            keep = []
            for c in picks:
                if c[3] not in ("W", "F"):
                    room -= 1
                    if room < 0:
                        why = "wave full"
                        continue
                keep.append(c)
            picks = keep
        queue[subject] = [picks[k:k + chunk] for k in range(0, len(picks), chunk)]
    sent = 0
    for turn in range(max(map(len, queue.values()))):
        for subject in SUBJECTS:
            if turn >= len(queue[subject]):
                continue
            est = estimate(subject, queue[subject][turn], unit)
            if budget and committed + est > budget:
                return sent, f"budget: ${committed:.2f} spent or expected of ${budget:.2f}, next job ~${est:.2f}"
            if submit(env, subject, queue[subject][turn]):
                return sent, "Google refused a job"
            committed += est
            sent += len(queue[subject][turn])
    return sent, why


def responses(env, d):
    """The job's per-request results, inlined or in a responses file, as dicts with a key and a response or error."""
    import httpx
    res = d.get("response") or {}
    inl = res.get("inlinedResponses")
    if isinstance(inl, dict):
        inl = inl.get("inlinedResponses")
    if inl:
        return [{"key": (x.get("metadata") or {}).get("key") or x.get("key"), **x} for x in inl]
    f = res.get("responsesFile")
    if f:
        r = httpx.get(f"{API}/download/v1beta/{f}:download", params={"alt": "media"}, headers=hdr(env), timeout=600)
        r.raise_for_status()
        return [json.loads(line) for line in r.text.splitlines() if line.strip()]
    return []


def collect(env, j, d):
    have = done(j["subject"])
    n_ok = n_bad = n_kept = n_trunc = 0
    total = 0.0
    with open(OUT, "a") as out:
        for x in responses(env, d):
            c = j["keys"].get(x.get("key"))
            resp = x.get("response")
            if not c or not resp:
                n_bad += 1
                continue
            c = tuple(c)
            rec = BR._gemini_parse(resp, j["submitted"], BACKEND)
            total += cost(j["subject"], rec["usage"])  # a cut-off answer is billed too
            if rec["finish_reason"] == "MAX_TOKENS" and not rec["text"].strip():
                with open(TRUNC, "a") as fh:
                    fh.write(json.dumps({"subject": j["subject"], "call": list(c), "batch_job": j["job"], **rec},
                                        ensure_ascii=False) + "\n")
                n_trunc += 1
                continue
            n_ok += 1
            if c in have:
                continue
            have.add(c)
            rec["latency_ms"] = None  # time from submission is not a model latency
            out.write(json.dumps({"subject": j["subject"], "item": c[0], "version": c[1], "kind": c[2], "task": c[3],
                                  "rep": c[4], "prompt_sha": SHA[c[:4]], "params": GEN,
                                  "ts": time.strftime("%Y-%m-%dT%H:%M:%S"), **rec, "batch_job": j["job"]},
                                 ensure_ascii=False) + "\n")
            n_kept += 1
    with open(RAW, "a") as fh:
        fh.write(json.dumps({"job": j["job"], "saved": time.strftime("%Y-%m-%dT%H:%M:%S"), "status": d},
                            ensure_ascii=False) + "\n")
    j.update(collected=True, collected_ok=n_ok, collected_kept=n_kept, collected_failed=n_bad, collected_truncated=n_trunc,
             est_cost_usd=round(total, 4))
    print(time.strftime("%H:%M:%S"), j["job"], f"collected {n_ok} answers ({n_kept} kept), {n_bad} failed,",
          f"{n_trunc} cut off with no text, ~${total:.3f} at batch price", flush=True)


def watch(env, send=False, chunk=400, budget=0.0, pool=None, wave=0, tries=0):
    """Collect the open jobs as they end. With `send`: after each collect, and when no job is open, send what is
    missing and fits (submit_all); stop when no job is open and nothing more can be sent."""
    import httpx

    def more():
        # a negative budget means no cap at all (the budget file is not read)
        sent, why = submit_all(env, chunk, pool, 0.0 if budget < 0 else budget_now(budget), wave, tries)
        print(time.strftime("%H:%M:%S"), f"sent {sent} calls;", why or "nothing else is missing",
              f"| collected jobs cost ~${spent():.2f}", flush=True)
        return sent

    while True:
        jobs = load()
        open_ = [j for j in jobs if not j.get("collected")]
        if not open_:
            if send and more():
                continue
            print(time.strftime("%H:%M:%S"), f"no open jobs; collected jobs cost ~${spent():.2f} at batch price", flush=True)
            return 0
        collected = False
        for j in open_:
            try:
                r = httpx.get(f"{API}/v1beta/{j['job']}", headers=hdr(env), timeout=120)
                r.raise_for_status()
                d = r.json()
            except Exception as e:  # noqa: BLE001 - a passing error: try again next pass
                print(time.strftime("%H:%M:%S"), "status failed:", type(e).__name__, str(e)[:200], flush=True)
                continue
            meta = d.get("metadata") or {}
            state = meta.get("state") or d.get("state")
            st = meta.get("batchStats") or {}
            age = (time.time() - j["submitted"]) / 60
            print(time.strftime("%H:%M:%S"), j["job"], j["subject"], state, f"{age:.0f} min,",
                  {k: v for k, v in st.items() if k != "requestCount"}, f"of {st.get('requestCount', j['n'])}", flush=True)
            if d.get("done") or state in END:
                if state in ("JOB_STATE_FAILED", "BATCH_STATE_FAILED"):
                    print("  error:", json.dumps(d.get("error"))[:400], flush=True)
                collect(env, j, d)
                JOBS.write_text(json.dumps([j if x["job"] == j["job"] else x for x in load()], indent=1))
                collected = True
        if collected and send:
            more()
        time.sleep(GAP)


def report():
    """Tokens and cost per task from the answers in hand, and what the whole block would cost at those means."""
    per_task = collections.Counter(c[3] for c in CELLS)
    for subject in SUBJECTS:
        agg = collections.defaultdict(lambda: [0, 0, 0, 0.0])
        for r in rows():
            if r.get("ok") and r.get("subject") == subject:
                u, a = r.get("usage") or {}, agg[r["task"]]
                a[0] += 1
                a[1] += u.get("prompt_tokens") or 0
                a[2] += (u.get("output_tokens") or 0) + (u.get("reasoning_tokens") or 0)
                a[3] += cost(subject, u)
        n = sum(a[0] for a in agg.values())
        got = sum(a[3] for a in agg.values())
        print(f"{subject}: {n} answers, ${got:.2f} for them (answers cut off with no text are extra: see the jobs file)")
        proj, unknown = 0.0, []
        for t in sorted(per_task):
            a = agg.get(t)
            if not a:
                unknown.append(t)
                continue
            full = per_task[t] * BR.REPS * a[3] / a[0]
            proj += full
            print(f"  {t:3} n={a[0]:4}  in {a[1] / a[0]:6.0f}  out+thinking {a[2] / a[0]:6.0f}  ${a[3] / a[0]:.4f} per answer"
                  f"  -> {per_task[t] * BR.REPS} answers ${full:.2f}")
        if n:
            print(f"  whole block at these means: ${proj:.2f}" + (f" (no answers yet for {', '.join(unknown)})" if unknown else ""))
    print(f"collected jobs so far: ${spent():.2f}")
    return 0


def cancel(env, name):
    import httpx
    r = httpx.post(f"{API}/v1beta/{name}:cancel", headers=hdr(env), timeout=120)
    print("cancel", name, r.status_code, r.text[:200], flush=True)
    return 0 if r.status_code == 200 else 1


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sample-step", type=int, default=0, help="send answer 0 of every Nth cell, both models")
    ap.add_argument("--submit-all", action="store_true", help="every missing call of both models")
    ap.add_argument("--core", action="store_true", help="with --submit-all: the core cells only")
    ap.add_argument("--plan-s", action="store_true", help="the reduced plan (module docstring)")
    ap.add_argument("--supplement", action="store_true",
                    help="the BS supplement (analysis-plan.md, Amendment 2026-12-07 H): every cell's answer 0 for both "
                         "models, collected and re-sent up to --tries times, then answer 1, then answer 2; no budget")
    ap.add_argument("--control", action="store_true",
                    help="with --supplement: the positive control as well (W on BS orig; asked for by the rule of "
                         "Amendment H and approved by the user on 2026-12-07)")
    ap.add_argument("--supplement2", action="store_true",
                    help="wording BX of the second supplement (analysis-plan.md, Amendment 2026-12-14 I): W on BX "
                         "patched, dangling and orig; every cell's answer 0 for both models, then answer 1, then "
                         "answer 2; files of its own in bench/essence/supp2/; --budget caps it (none: no cap)")
    ap.add_argument("--watch", action="store_true")
    ap.add_argument("--report", action="store_true")
    ap.add_argument("--dry", action="store_true", help="print how many calls are missing and what they should cost, and stop")
    ap.add_argument("--cancel", metavar="BATCH")
    ap.add_argument("--chunk", type=int, default=400, help="requests per job")
    ap.add_argument("--budget", type=float, default=0.0, help="USD; bench/essence/gemini-budget.txt overrides it")
    ap.add_argument("--wave", type=int, default=0, help="most association calls of one model in open jobs")
    ap.add_argument("--tries", type=int, default=3, help="most times one call is sent")
    a = ap.parse_args()
    if a.supplement2:  # files of its own, beside the other models' files of that supplement
        global OUT, JOBS, RAW, TRUNC, BUDGET
        d = DIR / "supp2"
        d.mkdir(exist_ok=True)
        OUT, JOBS, RAW = d / "results-x-gemini.jsonl", d / "gemini-batch-jobs.json", d / "gemini-batch-raw.jsonl"
        TRUNC, BUDGET = d / "gemini-batch-truncated.jsonl", d / "gemini-budget.txt"
    if a.report:
        return report()
    if a.supplement or a.supplement2:
        cells = SUPP2 if a.supplement2 else SUPP_CONTROL if a.control else SUPP
        rounds = [[(*c, rep) for c in cells] for rep in range(BR.REPS)]
        if a.dry:
            unit = unit_costs()
            for rep, pool in enumerate(rounds):
                miss = {s: missing(s, pool, a.tries) for s in SUBJECTS}
                print(f"answer {rep}: {len(pool)} calls per model | missing:", {s: len(m) for s, m in miss.items()},
                      "| expected cost at the block's mean W cost:", {s: round(estimate(s, m, unit), 2) for s, m in miss.items()})
            return 0
        env = load_env()
        for rep, pool in enumerate(rounds):
            print(time.strftime("%H:%M:%S"), f"supplement: answer {rep}", flush=True)
            watch(env, True, a.chunk, (a.budget or -1.0) if a.supplement2 else -1.0, pool, 0, a.tries)
        return 0
    pool = None
    if a.sample_step:
        pool = [(*c, 0) for c in CELLS[::a.sample_step]]
    elif a.plan_s:
        pool = plan_s()
    elif a.core:
        pool = calls()[:sum(map(core, CELLS)) * BR.REPS]
    if a.dry:
        unit = unit_costs()
        miss = {s: missing(s, pool, a.tries) for s in SUBJECTS}
        print(f"cells={len(CELLS)} core={sum(map(core, CELLS))} calls per model={len(pool or calls())} | missing:",
              {s: len(m) for s, m in miss.items()}, "| expected cost of the missing calls:",
              {s: round(estimate(s, m, unit), 2) for s, m in miss.items()},
              f"| collected jobs ${spent():.2f}, budget ${budget_now(a.budget):.2f}")
        for s, m in miss.items():
            print(" ", s, dict(collections.Counter(str(stratum(c)) for c in m)))
        return 0
    env = load_env()
    if a.cancel:
        return cancel(env, a.cancel)
    send = bool(a.sample_step or a.submit_all)
    if a.watch:
        return watch(env, send, a.chunk, a.budget, pool, a.wave, a.tries)
    if not send:
        ap.print_help()
        return 2
    sent, why = submit_all(env, a.chunk, pool, budget_now(a.budget), a.wave, a.tries)
    print(time.strftime("%H:%M:%S"), f"sent {sent} calls;", why or "nothing else is missing", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
