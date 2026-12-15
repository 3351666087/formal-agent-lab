"""Words-without-wiring control for open naming (task S), 2026-12-15.

Question: when a model names the documented source from a business-worded rule set, is it reading the wiring or the
words? The main study asked S ("What problem is this set of rules essentially dealing with?") on business originals
(BN orig), numbered originals and numbered scrambles, but never on business scrambles. A business scramble keeps every
state name and every event sentence and only changes where each rule goes, so it holds the words fixed and breaks the
wiring. Naming that survives the scramble can come from the words; naming that appears only on the original needs the
wiring. Designed after the main results were known (the user asked for a pure test of the 7 / 16 / 18-22% figures).

Cells, the 56 named-source items, three draws each, prompts from bench_items.prompt (same rendering as the main S):
  claude-fable-5.2, gemini-4-carbon, gemini-4-neon, qwen4-max   BN scrambled
  claude-opus-5.5                                                BN orig, BN scrambled, N orig (it had no S before)
Settings as each model's earlier S or set-2 runs: Claude through the Message Batches API at default effort, 32,000
max_tokens, no fallback, refusals kept; Gemini through the Gemini API in real time (maxOutputTokens 32,768), Vertex if
GEMINI_ROUTE=vertex; Qwen 4 Max in real time on Bailian with the main run's parameters.
Grading: the planned recognition question and the strict grader, DeepSeek, exactly as for the earlier S answers.

  python s_control.py claude-submit | claude-status | claude-fetch | others [workers] | grade | count
"""
import hashlib, json, os, sys, threading, time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "bench" / "set2"))
sys.path.insert(0, str(ROOT / "bench" / "recog-strict"))
import bench_items as B  # noqa: E402

ITEMS = sorted(json.loads(l)["item"] for l in open(ROOT / "bench/recog-node-check/gpt-blind/tags.jsonl"))
OUT_C, OUT_O, STATE = HERE / "results-claude.jsonl", HERE / "results-others.jsonl", HERE / "batches.json"
GR_RECOG, GR_STRICT = HERE / "recog-deepseek-chat.jsonl", HERE / "strict-deepseek-chat.jsonl"
FABLE, OPUS = "claude-fable-5-2", "claude-opus-5-5"
SUBJ = {FABLE: "claude-fable-5.2", OPUS: "claude-opus-5.5"}
PRICE = {FABLE: (4.0, 20.0), OPUS: (2.0, 10.0)}  # batch $ per million in / out
LOCK = threading.Lock()


def sha(t):
    return hashlib.sha256(t.encode()).hexdigest()[:16]


def cells():
    out = []
    for i in ITEMS:
        for s in ("claude-fable-5.2", "gemini-4-carbon", "gemini-4-neon", "qwen4-max", "claude-opus-5.5"):
            out.append((s, i, "BN", "scrambled"))
        out += [("claude-opus-5.5", i, "BN", "orig"), ("claude-opus-5.5", i, "N", "orig")]
    return [(s, i, v, k, r) for s, i, v, k in out for r in (0, 1, 2)]


def rows(path):
    if not path.exists():
        return []
    out = []
    for line in open(path):
        try:
            out.append(json.loads(line))
        except ValueError:
            continue
    return out


def key(r):
    return "|".join(map(str, (r["subject"], r["item"], r["version"], r["kind"], "S", r["rep"])))


def claude_jobs():
    js = []
    for n, (s, i, v, k, r) in enumerate(c for c in cells() if c[0].startswith("claude")):
        p = B.prompt(i, v, "S", k)
        model = FABLE if s == "claude-fable-5.2" else OPUS
        js.append({"custom_id": f"c{n:04d}", "model": model, "subject": s, "item": i, "version": v, "kind": k,
                   "rep": r, "prompt": p, "prompt_sha": sha(p)})
    return js


def main():
    cmd = sys.argv[1]
    if cmd == "count":
        print(len(cells()), Counter((c[0], c[2], c[3]) for c in cells()))
        return
    if cmd.startswith("claude"):
        import anthropic
        client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
        js = claude_jobs()
        meta = {j["custom_id"]: j for j in js}
        have = {x["custom_id"] for x in rows(OUT_C)}
        if cmd == "claude-submit":
            todo = [j for j in js if j["custom_id"] not in have]
            b = client.messages.batches.create(requests=[{"custom_id": j["custom_id"], "params": {
                "model": j["model"], "max_tokens": 32000, "messages": [{"role": "user", "content": j["prompt"]}]}}
                for j in todo])
            st = json.loads(STATE.read_text()) if STATE.exists() else []
            st.append({"id": b.id, "n": len(todo), "created": time.strftime("%Y-%m-%dT%H:%M:%S")})
            STATE.write_text(json.dumps(st, indent=1))
            print("submitted", b.id, len(todo))
            return
        st = json.loads(STATE.read_text())
        if cmd == "claude-status":
            for s in st:
                b = client.messages.batches.retrieve(s["id"])
                c = b.request_counts
                print(s["id"], b.processing_status, f"processing={c.processing} succeeded={c.succeeded} errored={c.errored}")
            return
        if cmd == "claude-fetch":
            n, spend = Counter(), 0.0
            with open(OUT_C, "a") as fh:
                for s in st:
                    b = client.messages.batches.retrieve(s["id"])
                    if b.processing_status != "ended":
                        print(s["id"], "not ended")
                        continue
                    for r in client.messages.batches.results(s["id"]):
                        if r.custom_id in have or r.result.type != "succeeded":
                            n["errored" if r.result.type != "succeeded" else "have"] += 1
                            continue
                        j, m = meta[r.custom_id], r.result.message
                        text = "".join(x.text for x in m.content if x.type == "text")
                        refused = m.stop_reason == "refusal"
                        x = {k: j[k] for k in ("subject", "item", "version", "kind", "rep", "prompt_sha", "custom_id")}
                        x.update(task="S", batch=s["id"], ok=bool(text.strip()) and not refused, refused=refused,
                                 text=text, stop_reason=m.stop_reason,
                                 stop_details=m.stop_details.model_dump() if getattr(m, "stop_details", None) else None,
                                 usage=m.usage.model_dump())
                        fh.write(json.dumps(x) + "\n")
                        have.add(r.custom_id)
                        n[(x["subject"], "refused" if refused else "ok")] += 1
                        u = x["usage"]
                        pi, po = PRICE[j["model"]]
                        spend += ((u.get("input_tokens") or 0) * pi + (u.get("output_tokens") or 0) * po) / 1e6
            print(dict(n), "batch $", round(spend, 2))
            return
    if cmd == "others":
        import others_l3i as O
        import bench_run as BR
        from bench_env import load_env
        env = load_env()
        workers = int(sys.argv[2]) if len(sys.argv) > 2 else 24
        have = {key(x) for x in rows(OUT_O) if x.get("ok")}
        todo = [c for c in cells() if not c[0].startswith("claude")
                and key(dict(subject=c[0], item=c[1], version=c[2], kind=c[3], rep=c[4])) not in have]
        print(len(todo), "calls", Counter(c[0] for c in todo), flush=True)
        done = [0]

        def one(c):
            s, i, v, k, r = c
            p = B.prompt(i, v, "S", k)
            if s.startswith("gemini"):
                rec = O.vertex(s, p) if os.environ.get("GEMINI_ROUTE") == "vertex" else O.gemini(env, s, p)
            else:
                rec = BR.call(env, "qwen4-max-rt", p)
            x = {"subject": s, "item": i, "version": v, "kind": k, "task": "S", "rep": r, "prompt_sha": sha(p),
                 "ts": time.strftime("%Y-%m-%dT%H:%M:%S"), **rec}
            with LOCK:
                with open(OUT_O, "a") as fh:
                    fh.write(json.dumps(x, ensure_ascii=False) + "\n")
                done[0] += 1
                if done[0] % 50 == 0:
                    print(time.strftime("%H:%M:%S"), done[0], "of", len(todo), flush=True)

        with ThreadPoolExecutor(workers) as ex:
            list(ex.map(one, todo))
        print("finished", flush=True)
        return
    if cmd == "grade":
        import re
        import bench_score as S
        import strict_judge as SJ
        from bench_env import load_env
        env = load_env()
        done_r = {x["id"] for x in rows(GR_RECOG)}
        done_s = {x["id"] for x in rows(GR_STRICT)}
        jobs = []
        for r in rows(OUT_C) + rows(OUT_O):
            if not r.get("ok") or not (r.get("text") or "").strip():
                continue
            p = B.prompt(r["item"], r["version"], "S", r["kind"])
            head = S.JUDGE_INTRO + "\n\n=== USER MESSAGE ===\n" + p + "\n\n=== GRADING ===\n"
            tail = "\n\n=== ANSWER TO GRADE ===\n" + r["text"] + "\n\n=== END OF ANSWER ===\nReturn only the JSON object."
            k = "S|" + key(r)
            if k not in done_r:
                jobs.append((GR_RECOG, k, head + S.RECOG_Q + tail, r["text"]))
            if SJ.cand(r["item"], r["text"]) and k not in done_s:
                d = B.load(r["item"])
                q = SJ.STRICT_Q.format(proto=d["proto"], states="; ".join(f'"{s}"' for s in d["P"]["states"].values()))
                jobs.append((GR_STRICT, k, head + q + tail, r["text"]))
        print(len(jobs), "to grade", flush=True)
        fh = {GR_RECOG: open(GR_RECOG, "a"), GR_STRICT: open(GR_STRICT, "a")}
        err = Counter()

        def g(j):
            out, jid, content, text = j
            res, e, usage = S.judge_call(env, "deepseek-chat", content)
            with LOCK:
                if res is None:
                    err[(e or "")[:40]] += 1
                    return
                fh[out].write(json.dumps({"id": jid, "res": res, "usage": usage, "tsha": sha(text)}) + "\n")
                fh[out].flush()

        with ThreadPoolExecutor(48) as ex:
            list(ex.map(g, jobs))
        print("errors", dict(err))


if __name__ == "__main__":
    main()
