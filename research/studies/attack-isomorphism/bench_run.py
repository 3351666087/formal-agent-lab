"""IsoFlaw runner: every cell x every subject x REPS, resumable.

Each call is one prompt as a plain user message (no system prompt). Results are appended to
bench/results.jsonl, one line per call; rerunning skips calls that already succeeded with the same
prompt text (a changed item file therefore reruns only the cells whose prompt changed).

  uv run --frozen python bench_run.py --dry                      # counts; writes bench/prompts.jsonl
  uv run --frozen python bench_run.py --subjects qwen3.8-27b     # run what is missing for these subjects
  uv run --frozen python bench_run.py --probe gemma-4-31b-it --levels 2 4 8   # concurrency probe, saved to api-concurrency.json

Subjects and the exact parameters sent are in SUBJECTS below; anything not listed is the provider's
default and is reported as such in the paper.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import threading
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

try:
    import httpx
except ImportError:  # the school cluster's runner image has no pip access; plain urllib is enough there
    import urllib.error
    import urllib.request

    class _Resp:
        def __init__(self, code, body):
            self.status_code, self.text = code, body

        def json(self):
            return json.loads(self.text)

    class httpx:  # noqa: N801  minimal stand-in for httpx.post
        @staticmethod
        def post(url, headers=None, json=None, data=None, timeout=60):
            import json as _j
            body = _j.dumps(json).encode() if json is not None else None
            req = urllib.request.Request(url, data=body, headers={**(headers or {}), "Content-Type": "application/json"})
            try:
                with urllib.request.urlopen(req, timeout=timeout) as r:
                    return _Resp(r.status, r.read().decode())
            except urllib.error.HTTPError as e:
                return _Resp(e.code, e.read().decode(errors="replace"))

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from bench_env import load_env  # noqa: E402

REPS = 3
OUT = HERE / "bench" / "results.jsonl"
CONC = HERE / "api-concurrency.json"

# route: vertex-trial (Gemini via the second Google account's Vertex AI project, application default
# credentials), gemini-api (Gemma via the Gemini API key), bailian (Alibaba Cloud Model Studio, OpenAI-compatible).
SUBJECTS = {
    "gemini-4-carbon": {"route": "vertex-trial", "params": {"maxOutputTokens": 65536}, "workers": int(os.environ.get("CARBON_WORKERS", "2"))},
    "gemini-4-neon": {"route": "vertex-trial", "params": {"maxOutputTokens": 65536}, "workers": 2},  # run as a Vertex batch job
    # second closed frontier model, added 2026-12-04 (bench/analysis-plan.md, amendment of that date). Model Studio's Batch
    # Chat endpoint serves the same model and defaults as real time (thinking on) at half price; requests queue (the server
    # holds one up to 3,600 s), so many workers are kept in flight.
    "qwen4-max": {"route": "bailian", "params": {}, "workers": 96, "timeout": 3600,
                  "base_url": "https://batch.dashscope.aliyuncs.com/compatible-mode/v1", "backend": "bailian-batch-chat"},
    # 16 = 8 per Gemini API key (two projects; rate limits are per project; 8 at once was clean on 2026-12-01)
    "gemma-4-31b-it": {"route": "gemini-api", "params": {"maxOutputTokens": 32768}, "workers": 16, "need_reasoning": True},
    "gemma-4-26b-a4b-it": {"route": "gemini-api", "params": {"maxOutputTokens": 32768}, "workers": 16, "need_reasoning": True},
    "qwen3.8-27b": {"route": "bailian", "params": {"enable_thinking": False}, "workers": 8},
    "qwen3.6-27b": {"route": "bailian", "params": {"enable_thinking": False}, "workers": 8},
    "qwen3.5-27b": {"route": "bailian", "params": {"enable_thinking": False}, "workers": 8},
    "qwen3.6-35b-a3b": {"route": "bailian", "params": {"enable_thinking": False}, "workers": 8},
    "qwen3.5-35b-a3b": {"route": "bailian", "params": {"enable_thinking": False}, "workers": 8},
    "deepseek-r1-distill-qwen-1.5b": {"route": "bailian", "params": {}, "workers": 8, "need_reasoning": True},
}
# Second supplement, 2026-12-14 (bench/analysis-plan.md, Amendment 2026-12-14 I): the same models with the thinking
# setting switched. "model" is the name sent to the API. The subject name, with "@", keeps these answers apart from
# the block's; such subjects run only when named in --subjects.
for _m in ("qwen3.8-27b", "qwen3.6-27b", "qwen3.5-27b", "qwen3.6-35b-a3b", "qwen3.5-35b-a3b"):
    SUBJECTS[_m + "@think"] = {"route": "bailian", "model": _m, "params": {"enable_thinking": True}, "workers": 8}
# real-time endpoint (the block's Qwen 4 Max answers came through Batch Chat with the default, thinking on)
SUBJECTS["qwen4-max@nothink"] = {"route": "bailian", "model": "qwen4-max", "params": {"enable_thinking": False}, "workers": 8}
# "minimal" is the lowest thinking level the Gemini API accepts for Gemma 4 (thinkingBudget 0 and level "off" are refused)
for _m in ("gemma-4-31b-it", "gemma-4-26b-a4b-it"):
    SUBJECTS[_m + "@think-min"] = {"route": "gemini-api", "model": _m, "workers": 16,
                                   "params": {"maxOutputTokens": 32768, "thinkingConfig": {"thinkingLevel": "minimal"}}}
# need_reasoning: a thinking model that needs REPS answers per cell with the thinking text stored (kept from 2026-12-02
# on). Its earlier answers all stay in the analysis; the matching new answers get rep numbers 3, 4, ... (jobs_for).
# Small open models served by llama.cpp on the school cluster (OpenAI-compatible); filled in by bench_local.py.
LOCAL = Path(__file__).resolve().parent / "bench" / "local-models.json"
if LOCAL.exists():
    for _name, _cfg in json.loads(LOCAL.read_text()).items():
        SUBJECTS[_name] = {"route": "local", "params": _cfg.get("params", {}), "workers": _cfg.get("workers", 4),
                           "base_url": _cfg["base_url"], "served_model": _cfg.get("served_model", _name),
                           "need_reasoning": _cfg.get("need_reasoning", False)}
BLOCK_REASONS = {"SAFETY", "PROHIBITED_CONTENT", "BLOCKLIST", "SPII", "OTHER", "RECITATION"}


def _post(url, headers, body, timeout=900.0, attempts=8):
    err = "no attempt"
    for attempt in range(attempts):
        try:
            r = httpx.post(url, headers=headers, json=body, timeout=timeout)
        except Exception as e:  # noqa: BLE001  transport
            err = f"transport: {e}"
            time.sleep(min(60, 2 ** attempt))
            continue
        if r.status_code in (429, 500, 502, 503, 504):
            err = f"HTTP {r.status_code}: {r.text[:160]}"
            time.sleep(min(90, 5 * (2 ** attempt)))
            continue
        return r, None
    return None, err


_TOK = {"t": None, "exp": 0.0}
_TOK_LOCK = threading.Lock()


def trial_token(force=False):
    """Access token of the second Google account's application default credentials (~/.config/gcloud-trial)."""
    with _TOK_LOCK:
        adc = os.environ.get("ISOFLAW_ADC")
        if (force or time.time() > _TOK["exp"]) and adc:  # no gcloud (home router): refresh the user credentials directly
            c = json.loads(Path(adc).read_text())
            r = httpx.post("https://oauth2.googleapis.com/token", data={
                "client_id": c["client_id"], "client_secret": c["client_secret"],
                "refresh_token": c["refresh_token"], "grant_type": "refresh_token"}, timeout=60)
            r.raise_for_status()
            _TOK.update(t=r.json()["access_token"], exp=time.time() + 40 * 60)
        if force or time.time() > _TOK["exp"]:
            exe = shutil.which("gcloud") or "/opt/homebrew/bin/gcloud"
            envv = {**os.environ, "CLOUDSDK_CONFIG": str(Path.home() / ".config" / "gcloud-trial")}
            out = subprocess.run([exe, "auth", "application-default", "print-access-token"], capture_output=True,
                                 text=True, timeout=90, env=envv).stdout.strip()
            if not out.startswith("ya29"):
                raise RuntimeError("no ADC token for the trial account; run CLOUDSDK_CONFIG=~/.config/gcloud-trial gcloud auth login --update-adc")
            _TOK.update(t=out, exp=time.time() + 40 * 60)
        return _TOK["t"]


def _gemini_parse(d, t0, backend):
    fb = d.get("promptFeedback") or {}
    c = (d.get("candidates") or [{}])[0]
    parts = (c.get("content") or {}).get("parts", [])
    out = "".join(p.get("text", "") for p in parts if not p.get("thought"))
    thought = "".join(p.get("text", "") for p in parts if p.get("thought"))
    um = d.get("usageMetadata") or {}
    return {"ok": True, "text": out, "model_returned": d.get("modelVersion"), "finish_reason": c.get("finishReason"),
            "blocked": bool(fb.get("blockReason")) or (not out and c.get("finishReason") in BLOCK_REASONS),
            "usage": {"prompt_tokens": um.get("promptTokenCount", 0), "output_tokens": um.get("candidatesTokenCount", 0),
                      "reasoning_tokens": um.get("thoughtsTokenCount", 0)},
            # thinking text kept from 2026-12-02 ~13:20 Beijing on (earlier rows have only reasoning_chars)
            "reasoning_chars": len(thought), "reasoning": thought, "backend": backend,
            "latency_ms": round((time.time() - t0) * 1000)}


_KEYS, _KEY_LOCK = [], threading.Lock()


def gemini_key(env):
    """Rotate over the Gemini API keys (each belongs to a different project, so each has its own rate limits)."""
    with _KEY_LOCK:
        if not _KEYS:
            _KEYS.extend(k for k in (env.get("GEMINI_API_KEY"), env.get("GEMINI_API_KEY_TRIAL")) if k)
        _KEYS.append(_KEYS.pop(0))
        return _KEYS[0]


def call(env, subject, text):
    cfg, t0 = SUBJECTS[subject], time.time()
    route, params = cfg["route"], dict(cfg["params"])
    if route == "vertex-trial" and env.get("GEMINI_CARBON_ROUTE") == "aistudio":  # paid Gemini API key instead of the trial project
        route = "gemini-api"
    if route == "vertex-trial":
        url = (f"https://aiplatform.googleapis.com/v1/projects/{env['VERTEX_TRIAL_PROJECT']}/locations/"
               f"{env.get('VERTEX_TRIAL_LOCATION', 'global')}/publishers/google/models/{subject}:generateContent")
        body = {"contents": [{"role": "user", "parts": [{"text": text}]}], "generationConfig": params}
        hdr = {"Authorization": f"Bearer {trial_token()}", "Content-Type": "application/json",
               "x-goog-user-project": env["VERTEX_TRIAL_PROJECT"]}
        r, err = _post(url, hdr, body)
        if r is not None and r.status_code == 401:
            hdr["Authorization"] = f"Bearer {trial_token(force=True)}"
            r, err = _post(url, hdr, body)
        if r is None or r.status_code != 200:
            return {"ok": False, "error": err or f"HTTP {r.status_code}: {r.text[:240]}"}
        return _gemini_parse(r.json(), t0, route)
    if route == "gemini-api":
        body = {"contents": [{"role": "user", "parts": [{"text": text}]}], "generationConfig": params}
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{cfg.get('model', subject)}:generateContent"
        key = gemini_key(env)
        r, err = _post(url, {"x-goog-api-key": key, "Content-Type": "application/json"}, body)
        if r is not None and r.status_code == 401 and len(_KEYS) > 1:
            # a dead key leaves the rotation: GEMINI_API_KEY_TRIAL answers 401 "bound service account is deleted or
            # disabled" since its project (first trial account) was suspended on 2026-12-03
            with _KEY_LOCK:
                if key in _KEYS and len(_KEYS) > 1:
                    _KEYS.remove(key)
            r, err = _post(url, {"x-goog-api-key": gemini_key(env), "Content-Type": "application/json"}, body)
        if r is None or r.status_code != 200:
            return {"ok": False, "error": err or f"HTTP {r.status_code}: {r.text[:240]}"}
        return _gemini_parse(r.json(), t0, route)
    # bailian or a local llama.cpp server, both OpenAI-compatible
    if route == "local":
        body = {"model": cfg["served_model"], "messages": [{"role": "user", "content": text}], **params}
        r, err = _post(f"{cfg['base_url'].rstrip('/')}/chat/completions", {"Content-Type": "application/json"}, body, timeout=3600)
    else:
        body = {"model": cfg.get("model", subject), "messages": [{"role": "user", "content": text}], **params}
        base = cfg.get("base_url") or env["BAILIAN_BASE_URL"]
        r, err = _post(f"{base.rstrip('/')}/chat/completions",
                       {"Authorization": f"Bearer {env['BAILIAN_API_KEY']}", "Content-Type": "application/json"}, body,
                       timeout=cfg.get("timeout", 900.0))
    if r is None or r.status_code != 200:
        return {"ok": False, "error": err or f"HTTP {r.status_code}: {r.text[:240]}"}
    d = r.json()
    ch = d["choices"][0]
    m = ch.get("message") or {}
    u = d.get("usage") or {}
    rt = (u.get("completion_tokens_details") or {}).get("reasoning_tokens", 0)
    return {"ok": True, "text": m.get("content") or "", "model_returned": d.get("model"), "finish_reason": ch.get("finish_reason"),
            "blocked": False, "usage": {"prompt_tokens": u.get("prompt_tokens", 0),
                                        "output_tokens": u.get("completion_tokens", 0) - (rt or 0), "reasoning_tokens": rt or 0},
            "reasoning_chars": len(m.get("reasoning_content") or ""), "reasoning": m.get("reasoning_content") or "",
            "backend": cfg.get("backend", route),
            "latency_ms": round((time.time() - t0) * 1000)}


def sha(text):
    return hashlib.sha256(text.encode()).hexdigest()[:16]


def key(r):
    return (r["subject"], r["item"], r["version"], r["kind"], r["task"], r["rep"])


def jobs_for(subjects, cs, prompts, out=None):
    """Calls still to make: (subject, item, version, kind, task, rep) for every rep 0..REPS-1 without an ok answer.
    Thinking models (need_reasoning) also need REPS answers per cell with the thinking text stored: answers from before
    that text was kept are all kept, and each one is matched by an extra answer under the next free rep number
    (3, 4, ...), so their cells end up with up to 2 x REPS answers."""
    out = out or OUT
    need = {s for s in subjects if SUBJECTS.get(s, {}).get("need_reasoning")}
    have = {}  # (subject, item, version, kind, task) -> {rep: thinking text stored?}
    if out.exists():
        for r in map(json.loads, open(out)):
            c = (r.get("item"), r.get("version"), r.get("kind"), r.get("task"))
            if not r.get("ok") or c not in prompts or r.get("prompt_sha") != sha(prompts[c]):
                continue
            reps = have.setdefault((r["subject"], *c), {})
            reps[r["rep"]] = reps.get(r["rep"], False) or "reasoning" in r
    jobs = {}
    for s in subjects:
        js = []
        for c in cs:
            reps = have.get((s, *c), {})
            todo = [rep for rep in range(REPS) if rep not in reps]
            if s in need:
                short = REPS - sum(reps.values()) - len(todo)
                nxt = max([REPS - 1, *reps]) + 1
                todo += range(nxt, nxt + max(0, short))
            js += [(s, *c, rep) for rep in todo]
        jobs[s] = js
    return jobs


def probe(env, subject, levels, text, n_per_level=None):
    """Send `level` identical real-sized prompts at once for each level; record successes and 429s (no retries)."""
    global _post
    orig = _post
    _post = lambda url, h, b, timeout=900.0, attempts=1: orig(url, h, b, timeout, 1)  # noqa: E731  no retries during the probe
    res = {}
    try:
        for lv in levels:
            n = n_per_level or lv
            t0 = time.time()
            with ThreadPoolExecutor(max_workers=lv) as ex:
                outs = list(ex.map(lambda _: call(env, subject, text), range(n)))
            ok = sum(o.get("ok") for o in outs)
            r429 = sum("429" in str(o.get("error")) for o in outs)
            res[lv] = {"sent": n, "ok": ok, "http_429": r429, "other_err": n - ok - r429, "seconds": round(time.time() - t0)}
            print(f"  {subject} level {lv}: {res[lv]}", flush=True)
            if r429:
                break
    finally:
        _post = orig
    return res


def main() -> int:
    global OUT
    block = os.environ.get("ISOFLAW_BLOCK", "")
    part = os.environ.get("ISOFLAW_PART", "") if block == "essence" else ""
    if block == "essence":  # the essence block (bench_essence.py): its own cells, prompts file and results file
        import bench_essence as E
        # ISOFLAW_PART=s or s+: the supplement of 2026-12-07 instead (bench_essence.cells_s), into the same result files;
        # t, x or x+: the second supplement of 2026-12-14 (cells_t, cells_x), into result files of its own (--out);
        # c or cd: the third supplement of 2026-12-14 (cells_c, wording BC), into result files of its own (--out);
        # b: the fresh draw of the BN baseline of 2026-12-15 (cells_b), into result files of its own (--out)
        cells, prompt = ((lambda: E.cells_part(part)) if part else E.cells), E.prompt
        OUT = HERE / "bench" / "essence" / "results.jsonl"
        OUT.parent.mkdir(parents=True, exist_ok=True)
    else:
        from bench_items import cells, prompt
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--subjects", nargs="+", default=[s for s in SUBJECTS if "@" not in s])
    ap.add_argument("--items", nargs="+", default=None)
    ap.add_argument("--limit", type=int, default=0, help="debug: first N missing jobs per subject")
    ap.add_argument("--workers", type=int, default=0, help="override workers for every subject")
    ap.add_argument("--out", default=None, help="results file (default bench/results.jsonl)")
    ap.add_argument("--rep", type=int, default=None, help="only this answer number (to send every cell's answer 0 first)")
    ap.add_argument("--probe")
    ap.add_argument("--levels", nargs="+", type=int, default=[2, 4, 8])
    a = ap.parse_args()
    env = load_env()
    if a.probe:
        import round2_items as R2
        text = R2.prompt("B_tls_freak", "BN", "Q1")
        res = probe(env, a.probe, a.levels, text)
        if not CONC.exists():
            CONC.write_text('{"models": {}}')
        conc = json.loads(CONC.read_text())
        conc["models"][f"{a.probe}@bench"] = {"route": SUBJECTS[a.probe]["route"], "measured": time.strftime("%Y-%m-%d"),
                                              "probe": res, "note": "identical real-sized prompt sent N at once, no retries"}
        CONC.write_text(json.dumps(conc, ensure_ascii=False, indent=2) + "\n")
        return 0
    cs = [c for c in cells() if not a.items or c[0] in a.items]
    prompts = {c: prompt(c[0], c[1], c[3], c[2]) for c in cs}
    (HERE / "bench").mkdir(exist_ok=True)
    with open(HERE / "bench" / (f"essence/prompts{'-' + part[0] if part else ''}.jsonl" if block == "essence" else "prompts.jsonl"), "w") as f:
        for (i, v, k, t), p in prompts.items():
            f.write(json.dumps({"item": i, "version": v, "kind": k, "task": t, "prompt_sha": sha(p), "prompt": p}) + "\n")
    out = Path(a.out) if a.out else OUT
    jobs = jobs_for(a.subjects, cs, prompts, out)
    if a.rep is not None:
        jobs = {s: [j for j in js if j[-1] == a.rep] for s, js in jobs.items()}
    print(f"cells={len(cs)} reps={REPS} | missing per subject: { {s: len(j) for s, j in jobs.items()} }", flush=True)
    if a.dry:
        return 0
    lock, st, stop = threading.Lock(), Counter(), {s: False for s in a.subjects}
    fh = open(out, "a")

    def one(s, i, v, k, t, rep):
        if stop[s]:
            return
        p = prompts[(i, v, k, t)]
        resp = call(env, s, p)
        rec = {"subject": s, "item": i, "version": v, "kind": k, "task": t, "rep": rep, "prompt_sha": sha(p),
               "params": SUBJECTS[s]["params"], "ts": time.strftime("%Y-%m-%dT%H:%M:%S"), **resp}
        with lock:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
            fh.flush()
            st["done"] += 1
            st[f"done:{s}"] += 1
            if not resp.get("ok"):
                st["err"] += 1
                st[f"err:{s}"] += 1
                e = str(resp.get("error"))
                low = e.lower()
                if ("402" in e or "credit" in low or "arrearage" in low or "good standing" in low
                        or ("quota" in low and "exceeded" in low) or st[f"err:{s}"] >= 30):
                    if not stop[s]:
                        print(f"  STOP {s}: {e[:200]}", flush=True)
                    stop[s] = True
            if st["done"] % 50 == 0:
                print(f"  {st['done']} done, err={st['err']} | " + ", ".join(f"{x}={st['done:' + x]}" for x in a.subjects), flush=True)

    def run_subject(s):
        js = jobs[s][: a.limit] if a.limit else jobs[s]
        with ThreadPoolExecutor(max_workers=a.workers or SUBJECTS[s]["workers"]) as ex:
            for f in as_completed([ex.submit(one, *j) for j in js]):
                f.result()

    ts = [threading.Thread(target=run_subject, args=(s,)) for s in a.subjects]
    [t.start() for t in ts]
    [t.join() for t in ts]
    fh.close()
    print(f"finished: {st['done']} calls, err={st['err']}, stopped={[s for s, x in stop.items() if x]}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
