"""Gemini 4 through the Gemini Developer API (AI Studio) Batch API, with the user's own key (env GEMINI_API_KEY).

Added 2026-12-03 ~16:55 Beijing (user: "Try 50"): a 50-call Carbon test, about $1, of whether AI Studio's batch queue
has more Gemini 4 capacity than Vertex's. The Batch API costs 50% of the standard price and targets 24 hours. A job
that is still running or pending after 48 hours expires and returns no results. Documentation:
ai.google.dev/gemini-api/docs/batch-mode, read 2026-12-03. Requests are inlined, which is fine well under the 20 MB
limit, and each one carries a "<number>-<prompt hash>" key. The trial credit does not apply; the key's own billing
pays. The Batch API rejects maxOutputTokens above 32,768 ("Decoding continuation is not supported for batch
requests"), so GEN caps it there and every row records the parameters actually sent. This matches the other channels in
practice. Of the 1,417 Carbon answers on 2026-12-03, none used more than 32,768 output and thinking tokens. The longest
was exactly 32,768, and Vertex had stopped it there itself, with finish reason CONTINUATION. Neon's longest was 18,741.

Calls come from the FRONT of the breadth-first queue, so cells with no answer yet go first, minus the one prompt that
Gemini 4 blocks at input. The same calls also sit in open Vertex batch jobs. If both channels answer, the extra answer
fills the cell's next repetition, or is dropped once the cell has 3. Every returned response goes to
results-gemini-online.jsonl under the results lock, with backend "aistudio-batch"; this includes input blocks, which
the Vertex collect also keeps. Jobs are recorded in bench/aistudio-batch-jobs.json, and each finished job's raw status
is appended to bench/aistudio-batch-raw.jsonl.

2026-12-03 ~18:40 Beijing the user topped up the key ($129.49 prepaid after the top-up), stopped every trial-credit
channel ("你现在赶紧全停掉，然后开跑AI Studio") and had all remaining Gemini 4 calls sent here. The expected cost, from
the tokens of the answers already in hand, was $39 for Carbon's 2,137 calls and $52 for Neon's 2,971. --submit-all sends
every missing call of both models, breadth-first: each cell's first answer before any cell's second. They go in jobs of
--chunk requests, skipping calls already in an open job here. Calls the stopped Deferred runner left open count as
missing, since nothing polls them now. If Google refuses a job, for example because of the enqueued-token limit,
--watch sends the rest after each collect. When no job is open any more, it resends whatever is still missing:
failed requests, and answers cut off with no text. It does so at most --refills times, and only while the collected
jobs' cost is under --budget.

  python bench_gemini_aistudio_batch.py --submit --subject gemini-4-carbon --n 50
  python bench_gemini_aistudio_batch.py --submit-all --watch --chunk 400 --budget 120 --refills 3
  python bench_gemini_aistudio_batch.py --watch           # poll every 2 min, collect each job that ends, stop when none is open
  python bench_gemini_aistudio_batch.py --cancel batches/ID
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
import bench_batch as B  # noqa: E402
import bench_gemini_deferred as D  # noqa: E402
import bench_gemini_online as G  # noqa: E402
import bench_run as BR  # noqa: E402
from bench_env import load_env  # noqa: E402

API = "https://generativelanguage.googleapis.com"
JOBS = HERE / "bench" / "aistudio-batch-jobs.json"
RAW = HERE / "bench" / "aistudio-batch-raw.jsonl"
TRUNC = HERE / "bench" / "aistudio-batch-truncated.jsonl"  # MAX_TOKENS with no answer text, kept out of the results
BACKEND = "aistudio-batch"
BLOCKED = {"3aa6e2b6676a3d81"}  # N43_dns_rebinding PN R: Gemini 4 blocks it at input on every channel
# the REST status says BATCH_STATE_*, the SDK docs JOB_STATE_*
END = tuple(p + x for p in ("JOB_STATE_", "BATCH_STATE_") for x in ("SUCCEEDED", "FAILED", "CANCELLED", "EXPIRED"))
GAP = 120
GEN = {**B.GEN, "maxOutputTokens": min(B.GEN["maxOutputTokens"], 32768)}


def hdr(env):
    return {"x-goog-api-key": env["GEMINI_API_KEY"], "Content-Type": "application/json"}


def load():
    return json.loads(JOBS.read_text()) if JOBS.exists() else []


SUBJECTS = ("gemini-4-carbon", "gemini-4-neon")


def missing(env, subject):
    """Every missing call of this model, breadth-first, minus the blocked prompt and the calls in open jobs here."""
    B.deferred_open = lambda subj: collections.Counter()  # nothing polls the Deferred calls any more
    run = G.Runner(env, subject, 0, 1e9)
    run.rebuild()
    held = collections.Counter(s for j in load() if not j.get("collected") and j["subject"] == subject
                               for s in j["keys"].values())
    out = []
    for s in run.queue:
        if s in BLOCKED:
            continue
        if held[s] > 0:
            held[s] -= 1
            continue
        out.append(s)
    return run, out


def submit_all(env, chunk):
    """Send every missing call of both models in jobs of `chunk`. Returns (calls sent, False if Google refused one)."""
    sent = 0
    for subject in SUBJECTS:
        run, picks = missing(env, subject)
        for k in range(0, len(picks), chunk):
            if submit(env, subject, 0, run=run, picks=picks[k:k + chunk]):
                return sent, False
            sent += len(picks[k:k + chunk])
    return sent, True


def spent():
    return sum(j.get("est_cost_usd") or 0 for j in load())


def submit(env, subject, n, run=None, picks=None):
    import httpx
    if run is None:
        run = G.Runner(env, subject, 0, 1e9)
        run.rebuild()
    if picks is None:
        picks = [s for s in dict.fromkeys(run.queue) if s not in BLOCKED][:n]
    keys = {f"{q:04d}-{s}": s for q, s in enumerate(picks)}
    reqs = [{"request": {"contents": [{"role": "user", "parts": [{"text": run.groups[s][0]}]}], "generationConfig": GEN},
             "metadata": {"key": k}} for k, s in keys.items()]
    stamp = time.strftime("%Y%m%d-%H%M%S")
    body = {"batch": {"display_name": f"isoflaw-{stamp}-{subject.split('-')[-1]}",
                      "input_config": {"requests": {"requests": reqs}}}}
    r = httpx.post(f"{API}/v1beta/models/{subject}:batchGenerateContent", headers=hdr(env), json=body, timeout=300)
    if r.status_code != 200:
        print("submit failed:", r.status_code, r.text[:600], flush=True)
        return 1
    d = r.json()
    name = d.get("name") or (d.get("metadata") or {}).get("name")
    jobs = load()
    jobs.append({"job": name, "subject": subject, "n": len(reqs), "keys": keys, "submitted": time.time(),
                 "ts": stamp, "collected": False})
    JOBS.write_text(json.dumps(jobs, indent=1))
    print(time.strftime("%H:%M:%S"), "submitted", name, len(reqs), "requests for", subject,
          f"({len(set(picks))} prompts)", flush=True)
    return 0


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
    run = G.Runner(env, j["subject"], 0, 1e9)
    n_ok = n_bad = n_kept = n_trunc = 0
    cost = 0.0
    pi, po = D.HALF[j["subject"]]
    for x in responses(env, d):
        s = j["keys"].get(x.get("key"))
        resp = x.get("response")
        if not s or not resp:
            n_bad += 1
            continue
        rec = BR._gemini_parse(resp, j["submitted"], BACKEND)
        if rec["finish_reason"] == "MAX_TOKENS" and not rec["text"].strip():
            # cut off by this channel's 32,768-token cap before any answer text: not an answer; the call stays missing
            with open(TRUNC, "a") as fh:
                fh.write(json.dumps({"subject": j["subject"], "prompt_sha": s, "batch_job": j["job"], **rec},
                                    ensure_ascii=False) + "\n")
            n_trunc += 1
            continue
        rec["latency_ms"] = None  # time from submission is not a model latency
        rec["batch_job"] = j["job"]
        rec["params"] = GEN  # overrides the default parameters Runner.write records
        u = rec["usage"]
        cost += (u["prompt_tokens"] * pi + (u["output_tokens"] + u["reasoning_tokens"]) * po) / 1e6
        n_ok += 1
        n_kept += bool(run.write(s, rec))
    with open(RAW, "a") as fh:
        fh.write(json.dumps({"job": j["job"], "saved": time.strftime("%Y-%m-%dT%H:%M:%S"), "status": d},
                            ensure_ascii=False) + "\n")
    j.update(collected=True, collected_ok=n_ok, collected_kept=n_kept, collected_failed=n_bad, collected_truncated=n_trunc,
             est_cost_usd=round(cost, 4))
    print(time.strftime("%H:%M:%S"), j["job"], f"collected {n_ok} answers ({n_kept} kept), {n_bad} failed, {n_trunc} cut off with no text,",
          f"~${cost:.3f} at batch price", flush=True)


def watch(env, all_sent=True, chunk=400, budget=0.0, refills=0):
    """`all_sent` False: a --submit-all was cut short, so send the rest after each collect until Google takes it all.
    `refills`: resend rounds once no job is open, while the collected jobs cost under `budget`."""
    import httpx
    rounds = 0
    while True:
        jobs = load()
        open_ = [j for j in jobs if not j.get("collected")]
        if not open_:
            if all_sent and rounds < refills and spent() < budget:
                rounds += 1
                sent, all_sent = submit_all(env, chunk)
                print(time.strftime("%H:%M:%S"), f"refill round {rounds}: resent {sent} missing calls,",
                      f"collected jobs cost ~${spent():.2f} so far", flush=True)
                if sent:
                    continue
            print(time.strftime("%H:%M:%S"), "no open AI Studio batch jobs; collected jobs cost",
                  f"~${spent():.2f} at batch price", flush=True)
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
                  {k: v for k, v in st.items() if k != "requestCount"}, f"of {st.get('requestCount', j['n'])}",
                  flush=True)
            if d.get("done") or state in END:
                if state in ("JOB_STATE_FAILED", "BATCH_STATE_FAILED"):
                    print("  error:", json.dumps(d.get("error"))[:400], flush=True)
                collect(env, j, d)
                jobs = [j if x["job"] == j["job"] else x for x in load()]
                JOBS.write_text(json.dumps(jobs, indent=1))
                collected = True
        if collected and not all_sent:
            sent, all_sent = submit_all(env, chunk)
            print(time.strftime("%H:%M:%S"), f"sent {sent} more calls{'' if all_sent else '; Google refused the rest'}",
                  flush=True)
        time.sleep(GAP)


def cancel(env, name):
    import httpx
    r = httpx.post(f"{API}/v1beta/{name}:cancel", headers=hdr(env), timeout=120)
    print("cancel", name, r.status_code, r.text[:200], flush=True)
    return 0 if r.status_code == 200 else 1


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--submit", action="store_true")
    ap.add_argument("--subject", default="gemini-4-carbon")
    ap.add_argument("--n", type=int, default=50)
    ap.add_argument("--watch", action="store_true")
    ap.add_argument("--cancel", metavar="BATCH")
    ap.add_argument("--submit-all", action="store_true", help="every missing call of both models")
    ap.add_argument("--chunk", type=int, default=400, help="requests per job")
    ap.add_argument("--budget", type=float, default=0.0, help="no refill once collected jobs cost this much (USD)")
    ap.add_argument("--refills", type=int, default=0, help="resend rounds once no job is open")
    a = ap.parse_args()
    env = load_env()
    all_sent = True
    if a.submit_all:
        sent, all_sent = submit_all(env, a.chunk)
        print(time.strftime("%H:%M:%S"), f"submit-all: sent {sent} calls{'' if all_sent else '; Google refused the rest'}",
              flush=True)
    if a.submit:
        return submit(env, a.subject, a.n)
    if a.watch:
        return watch(env, all_sent, a.chunk, a.budget, a.refills)
    if a.cancel:
        return cancel(env, a.cancel)
    ap.print_help()
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
