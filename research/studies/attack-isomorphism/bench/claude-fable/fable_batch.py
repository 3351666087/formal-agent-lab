"""Claude Fable 5.2 as a fourth closed model on the recognition and scrambling cells (set 1, approved 2026-12-15).

Cells, three draws each, prompts identical to the other models':
  essence block   every L0-L3 cell the other models answered (bench_essence.cells(), tasks L0-L3)
  main benchmark  the open question S on items with a source: PN original, N original, N scrambled, BN original
Default settings: Fable 5.2's default effort, thinking as the API runs it, no sampling parameters, no fallback model
(a fallback would mix another model's answers into the data). A refusal is kept as its own outcome (ok false,
refused true) and never refilled.
Answers go to this folder, not to bench/essence/, so existing tables do not change until the analysis reads them.

  python fable_batch.py count | submit | status | fetch | resubmit-errors
"""
import hashlib, json, sys, time
from pathlib import Path

import anthropic

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import bench_essence as E  # noqa: E402
import bench_items as B  # noqa: E402

HERE = Path(__file__).parent
MODEL, SUBJECT = "claude-fable-5-2", "claude-fable-5.2"
REPS = (0, 1, 2)
JOBS, STATE = HERE / "jobs.json", HERE / "batches.json"
OUT_E, OUT_S = HERE / "results-essence.jsonl", HERE / "results-main.jsonl"


def sha(t):
    return hashlib.sha256(t.encode()).hexdigest()[:16]


def jobs():
    out = []
    for item, ver, kind, task in E.cells():
        if task.startswith("L"):
            p = E.prompt(item, ver, task, kind)
            out += [{"block": "essence", "item": item, "version": ver, "kind": kind, "task": task, "rep": r, "prompt": p} for r in REPS]
    for item in B.ITEMS:
        if not B.has_p(item):
            continue
        cells = [("PN", "orig"), ("N", "orig"), ("N", "scrambled")] + ([("BN", "orig")] if B.has_b(item) else [])
        for ver, kind in cells:
            p = B.prompt(item, ver, "S", kind)
            out += [{"block": "main", "item": item, "version": ver, "kind": kind, "task": "S", "rep": r, "prompt": p} for r in REPS]
    for n, j in enumerate(out):
        j["custom_id"] = f"r{n:05d}"
        j["prompt_sha"] = sha(j["prompt"])
    return out


def req(j):
    return {"custom_id": j["custom_id"],
            "params": {"model": MODEL, "max_tokens": 32000, "messages": [{"role": "user", "content": j["prompt"]}]}}


def done_ids():
    ids = set()
    for f in (OUT_E, OUT_S):
        if f.exists():
            ids |= {json.loads(x)["custom_id"] for x in open(f)}
    return ids


def main():
    cmd = sys.argv[1]
    client = anthropic.Anthropic()
    if cmd == "count":
        js = jobs()
        from collections import Counter
        print(len(js), Counter((j["block"], j["task"], j["version"], j["kind"]) for j in js))
        return
    if cmd in ("submit", "resubmit-errors"):
        js = jobs()
        JOBS.write_text(json.dumps({j["custom_id"]: {k: v for k, v in j.items() if k != "prompt"} for j in js}))
        have = done_ids()
        todo = [j for j in js if j["custom_id"] not in have]
        state = json.loads(STATE.read_text()) if STATE.exists() else []
        b = client.messages.batches.create(requests=[req(j) for j in todo])
        state.append({"id": b.id, "n": len(todo), "created": time.strftime("%Y-%m-%dT%H:%M:%S")})
        STATE.write_text(json.dumps(state, indent=1))
        print("submitted", b.id, len(todo))
        return
    state = json.loads(STATE.read_text())
    if cmd == "status":
        for s in state:
            b = client.messages.batches.retrieve(s["id"])
            c = b.request_counts
            print(s["id"], b.processing_status, f"processing={c.processing} succeeded={c.succeeded} errored={c.errored} canceled={c.canceled} expired={c.expired}", flush=True)
        return
    if cmd == "fetch":
        meta = json.loads(JOBS.read_text())
        have = done_ids()
        n = {"ok": 0, "refused": 0, "errored": 0}
        fe, fs = open(OUT_E, "a"), open(OUT_S, "a")
        for s in state:
            b = client.messages.batches.retrieve(s["id"])
            if b.processing_status != "ended":
                print(s["id"], "not ended")
                continue
            for r in client.messages.batches.results(s["id"]):
                cid = r.custom_id
                if cid in have:
                    continue
                if r.result.type != "succeeded":
                    n["errored"] += 1
                    continue
                m = r.result.message
                j = meta[cid]
                text = "".join(x.text for x in m.content if x.type == "text")
                refused = m.stop_reason == "refusal"
                row = {"subject": SUBJECT, "item": j["item"], "version": j["version"], "kind": j["kind"], "task": j["task"],
                       "rep": j["rep"], "prompt_sha": j["prompt_sha"], "custom_id": cid, "batch": s["id"],
                       "ok": bool(text.strip()) and not refused, "refused": refused, "text": text,
                       "stop_reason": m.stop_reason,
                       "stop_details": m.stop_details.model_dump() if getattr(m, "stop_details", None) else None,
                       "model_returned": m.model, "usage": m.usage.model_dump()}
                (fe if j["block"] == "essence" else fs).write(json.dumps(row) + "\n")
                have.add(cid)
                n["refused" if refused else "ok"] += 1
        fe.close(), fs.close()
        print(n)


if __name__ == "__main__":
    main()
