"""The reworded multiple-choice question (set2.py, group l3i) for the other closed models, three draws per cell:
Gemini 4 Carbon and Neon through the Gemini API in real time (maxOutputTokens 32,768, nothing else set, as the main
run), and Qwen 4 Max through the same Bailian Batch Chat endpoint and settings as its main run (bench_run.SUBJECTS).
Real time rather than the Batch API, so the answers come back today. Rows go to results-others.jsonl; a call without
an ok answer is retried on the next run of this script.

  python others_l3i.py [workers] [subject,subject]
"""
import json, os, sys, threading, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE))
import bench_essence as E  # noqa: E402
import bench_run as BR  # noqa: E402
from bench_env import load_env  # noqa: E402
from set2 import l3i_prompt, sha  # noqa: E402

OUT = HERE / "results-others.jsonl"
GEN = {"maxOutputTokens": 32768}
SUBJECTS = ("gemini-4-carbon", "gemini-4-neon", "qwen4-max")
LOCK = threading.Lock()


def gemini(env, model, text):
    import httpx
    t0 = time.time()
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    body = {"contents": [{"role": "user", "parts": [{"text": text}]}], "generationConfig": GEN}
    for attempt in range(6):
        try:
            r = httpx.post(url, headers={"x-goog-api-key": env["GEMINI_API_KEY"], "Content-Type": "application/json"},
                           json=body, timeout=900)
        except httpx.HTTPError as e:
            err = repr(e)
        else:
            if r.status_code == 200:
                return BR._gemini_parse(r.json(), t0, "gemini-api")
            err = f"HTTP {r.status_code}: {r.text[:240]}"
            if r.status_code not in (429, 500, 502, 503, 504):
                break
        time.sleep(10 * (attempt + 1))
    return {"ok": False, "error": err}


_TOK = {"t": 0, "v": ""}


def vertex(model, text):
    """Gemini through Vertex AI on the AI Studio project (billed to its Cloud billing account), used once the AI
    Studio prepayment ran out on 2026-12-15; same model and generationConfig."""
    import httpx, subprocess
    t0 = time.time()
    with LOCK:
        if time.time() - _TOK["t"] > 1800:
            _TOK["v"] = subprocess.run(["gcloud", "auth", "print-access-token"], capture_output=True, text=True).stdout.strip()
            _TOK["t"] = time.time()
    url = f"https://aiplatform.googleapis.com/v1/projects/{VERTEX_PROJECT}/locations/global/publishers/google/models/{model}:generateContent"
    body = {"contents": [{"role": "user", "parts": [{"text": text}]}], "generationConfig": GEN}
    err = None
    for attempt in range(6):
        try:
            r = httpx.post(url, headers={"Authorization": "Bearer " + _TOK["v"], "Content-Type": "application/json"},
                           json=body, timeout=900)
        except httpx.HTTPError as e:
            err = repr(e)
        else:
            if r.status_code == 200:
                return BR._gemini_parse(r.json(), t0, "vertex")
            err = f"HTTP {r.status_code}: {r.text[:240]}"
            if r.status_code not in (429, 500, 502, 503, 504):
                break
        time.sleep(10 * (attempt + 1))
    return {"ok": False, "error": err}


VERTEX_PROJECT = "snappy-byte-464411-n8"
# Qwen 4 Max in real time with the main run's parameters (none set, thinking as the API runs it); the Batch Chat
# endpoint of the main run returned nothing in 15 minutes on 2026-12-15
BR.SUBJECTS["qwen4-max-rt"] = {"route": "bailian", "model": "qwen4-max", "params": {}, "workers": 64, "timeout": 1800}


def main():
    workers = int(sys.argv[1]) if len(sys.argv) > 1 else 24
    env = load_env()
    cells = [c for c in E.cells() if c[3] == "L3" and c[1] == "BN"]
    have = set()
    if OUT.exists():
        for line in open(OUT):
            try:
                r = json.loads(line)
            except ValueError:  # a line cut off when an earlier run was stopped
                continue
            if r.get("ok"):
                have.add((r["subject"], r["item"], r["kind"], r["rep"]))
    only = sys.argv[2].split(",") if len(sys.argv) > 2 else SUBJECTS
    # Gemini: one draw per cell, as its main run on these cells (analysis-plan.md, Deviation 2026-12-06 C)
    todo = [(s, i, k, rep) for rep in (0, 1, 2) for i, v, k, t in cells for s in only
            if (s, i, k, rep) not in have and (rep == 0 or not s.startswith("gemini"))]
    print(len(todo), "calls to make", flush=True)
    done = [0]

    def one(job):
        s, i, k, rep = job
        p = l3i_prompt(i, k)
        if s.startswith("gemini"):  # GEMINI_ROUTE=aistudio: the Gemini API key again (prepayment topped up)
            rec = gemini(env, s, p) if os.environ.get("GEMINI_ROUTE") == "aistudio" else vertex(s, p)
        else:
            rec = BR.call(env, "qwen4-max-rt", p)
        row = {"subject": s, "item": i, "version": "BN", "kind": k, "task": "L3i", "rep": rep, "prompt_sha": sha(p),
               "ts": time.strftime("%Y-%m-%dT%H:%M:%S"), **rec}
        with LOCK:
            with open(OUT, "a") as fh:
                fh.write(json.dumps(row, ensure_ascii=False) + "\n")
            done[0] += 1
            if done[0] % 100 == 0:
                print(time.strftime("%H:%M:%S"), done[0], "of", len(todo), flush=True)

    with ThreadPoolExecutor(workers) as ex:
        list(ex.map(one, todo))
    print("finished", flush=True)


if __name__ == "__main__":
    main()
