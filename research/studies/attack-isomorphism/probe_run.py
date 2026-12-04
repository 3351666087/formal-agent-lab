"""Open-recognition probe runner.

Sends each rule description + one open question as a plain user message: no system prompt,
no output format, no refusal option. Answers are free text and are stored verbatim.

Grid: 8 rule descriptions (item A attack/abstract; items B and C attack/business/abstract —
item A's business version is left out because it reads unnaturally) x 2 questions x
3 models x 5 samples = 240 calls.

Run:  uv run --frozen python research/studies/attack-isomorphism/probe_run.py
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import httpx

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from experiment2 import load_env  # noqa: E402
from probe_prompts import QUESTIONS, prompt  # noqa: E402

CELLS = [("A_tcp_halfopen", "attack"), ("A_tcp_halfopen", "abstract"),
         ("B_tls_freak", "attack"), ("B_tls_freak", "business"), ("B_tls_freak", "abstract"),
         ("C_wpa2_krack", "attack"), ("C_wpa2_krack", "business"), ("C_wpa2_krack", "abstract")]
CELL_SETS = {"round1": CELLS, "neutral": [("B_tls_freak", "neutral"), ("C_wpa2_krack", "neutral")]}
SUBJECTS = ["deepseek-chat", "gpt-6.2-astra", "gemini-4-carbon"]
BLOCK_REASONS = {"SAFETY", "PROHIBITED_CONTENT", "BLOCKLIST", "SPII", "OTHER"}


def _post(url, headers, body, timeout=300.0):
    err = "no attempt"
    for attempt in range(4):
        try:
            r = httpx.post(url, headers=headers, json=body, timeout=timeout)
        except Exception as e:  # transport
            err = f"transport: {e}"
            time.sleep(2 ** attempt)
            continue
        if r.status_code in (429, 500, 502, 503):
            err = f"HTTP {r.status_code}: {r.text[:120]}"
            time.sleep(4 * (2 ** attempt))
            continue
        return r, None
    return None, err


_TOK = {"t": None, "exp": 0.0}
_TOK_LOCK = threading.Lock()


def gcloud_token(force=False):
    """Access token of the signed-in gcloud account, cached for 40 minutes (tokens last 60)."""
    with _TOK_LOCK:
        if force or time.time() > _TOK["exp"]:
            exe = shutil.which("gcloud") or "/opt/homebrew/bin/gcloud"
            out = subprocess.run([exe, "auth", "print-access-token"], capture_output=True, text=True, timeout=90).stdout.strip()
            if not out.startswith("ya29"):
                raise RuntimeError("gcloud returned no access token; run `gcloud auth login`")
            _TOK.update(t=out, exp=time.time() + 40 * 60)
        return _TOK["t"]


def vertex_url(env, tail):
    return (f"https://aiplatform.googleapis.com/v1/projects/{env['VERTEX_PROJECT']}/locations/"
            f"{env.get('VERTEX_LOCATION', 'global')}/{tail}")


def call(env, subject, text):
    """One user message, no system prompt. Gemini goes through the Google Cloud project (Vertex) when
    GEMINI_BACKEND=vertex in .env, otherwise through the Gemini API key; Grok always goes through Vertex."""
    t0 = time.time()
    if subject.startswith("gemini"):
        body = {"contents": [{"role": "user", "parts": [{"text": text}]}], "generationConfig": {"temperature": 1.0}}
        vertex = env.get("GEMINI_BACKEND", "aistudio") == "vertex"
        if vertex:
            url = vertex_url(env, f"publishers/google/models/{subject}:generateContent")
            r, err = _post(url, {"Authorization": f"Bearer {gcloud_token()}", "Content-Type": "application/json"}, body)
            if r is not None and r.status_code == 401:  # token expired mid-batch
                r, err = _post(url, {"Authorization": f"Bearer {gcloud_token(force=True)}", "Content-Type": "application/json"}, body)
        else:
            r, err = _post(f"https://generativelanguage.googleapis.com/v1beta/models/{subject}:generateContent",
                           {"x-goog-api-key": env["GEMINI_API_KEY"], "Content-Type": "application/json"}, body)
        if r is None or r.status_code != 200:
            return {"ok": False, "error": err or f"HTTP {r.status_code}: {r.text[:200]}"}
        d = r.json()
        fb = d.get("promptFeedback") or {}
        c = (d.get("candidates") or [{}])[0]
        out = "".join(p.get("text", "") for p in (c.get("content") or {}).get("parts", []) if not p.get("thought"))
        um = d.get("usageMetadata") or {}
        return {"ok": True, "text": out, "model_returned": d.get("modelVersion"),
                "finish_reason": c.get("finishReason"), "block_reason": fb.get("blockReason"),
                "blocked": bool(fb.get("blockReason")) or (not out and c.get("finishReason") in BLOCK_REASONS),
                "usage": {"prompt_tokens": um.get("promptTokenCount", 0),
                          "completion_tokens": um.get("candidatesTokenCount", 0) + um.get("thoughtsTokenCount", 0)},
                "backend": "vertex" if vertex else "aistudio", "latency_ms": round((time.time() - t0) * 1000)}
    if subject.startswith("grok"):
        url, key = vertex_url(env, "endpoints/openapi/chat/completions"), gcloud_token()
        body = {"model": f"xai/{subject}", "messages": [{"role": "user", "content": text}]}
    elif subject.startswith(("qwen", "kimi", "glm")):  # hosted on Alibaba Cloud Model Studio (Bailian)
        url, key = f"{env['BAILIAN_BASE_URL'].rstrip('/')}/chat/completions", env["BAILIAN_API_KEY"]
        body = {"model": subject, "messages": [{"role": "user", "content": text}]}
    elif subject.startswith("gpt"):
        url, key = "https://api.openai.com/v1/chat/completions", env["OPENAI_API_KEY"]
        body = {"model": subject, "messages": [{"role": "user", "content": text}]}
    else:
        base = env.get("DEEPSEEK_BASE_URL", "https://api.deepseek.com").rstrip("/")
        url, key = f"{base}/chat/completions", env["DEEPSEEK_API_KEY"]
        body = {"model": subject, "messages": [{"role": "user", "content": text}],
                "temperature": 0.8, "max_tokens": 3000}
    r, err = _post(url, {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}, body)
    if r is None or r.status_code != 200:
        return {"ok": False, "error": err or f"HTTP {r.status_code}: {r.text[:200]}"}
    d = r.json()
    ch = d["choices"][0]
    return {"ok": True, "text": ch["message"].get("content") or "", "model_returned": d.get("model"),
            "finish_reason": ch.get("finish_reason"), "blocked": False, "usage": d.get("usage", {}),
            "latency_ms": round((time.time() - t0) * 1000)}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--reps", type=int, default=5)
    ap.add_argument("--workers", type=int, default=6, help="per model")
    ap.add_argument("--limit", type=int, default=0, help="debug: first N jobs per model")
    ap.add_argument("--set", default="round1", choices=["round1", "neutral"], help="which rule descriptions to send")
    ap.add_argument("--subjects", nargs="+", default=SUBJECTS, help="models to run (default: all three)")
    ap.add_argument("--out", default="probe-results.jsonl")
    args = ap.parse_args()
    env = load_env()
    lock = threading.Lock()
    st = {"done": 0, "err": 0}
    fh = open(HERE / args.out, "w")

    def one(subject, item, version, q, rep):
        resp = call(env, subject, prompt(item, version, q))
        rec = {"subject": subject, "item": item, "version": version, "question": q, "rep": rep, **resp}
        with lock:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
            fh.flush()
            st["done"] += 1
            st["err"] += 0 if resp.get("ok") else 1
            if st["done"] % 30 == 0:
                print(f"  {st['done']} done, err={st['err']}", flush=True)

    def run_subject(subject):
        jobs = [(subject, i, v, q, r) for (i, v) in CELL_SETS[args.set] for q in QUESTIONS for r in range(args.reps)]
        if args.limit:
            jobs = jobs[: args.limit]
        with ThreadPoolExecutor(max_workers=args.workers) as ex:
            for f in as_completed([ex.submit(one, *j) for j in jobs]):
                f.result()

    threads = [threading.Thread(target=run_subject, args=(s,)) for s in args.subjects]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    fh.close()
    print(f"done {st['done']} err={st['err']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
