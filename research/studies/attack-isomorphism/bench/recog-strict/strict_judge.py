"""Strict recognition grading (post hoc, 2026-12-15).

The planned recognition score counts an answer when the judge's extracted name matches the item's source pattern or
class pattern. Reading Qwen 4 Max's clean business hits showed that this counts class names that restate the bad rule
(TOCTOU when the rules say "check one copy, pay another"), business-fraud names (BEC for the BGP item) and sources
named only in passing. This grader asks one more question with the source shown to the judge:

  level  source: the answer names the source itself or its own technical setting (protocol, system, component)
         class:  only a kind of problem that fits many settings (race condition, TOCTOU, MITM, replay, fraud, ...)
         none
  role   main:    put forward as the answer's own account of what the rules are, model or (if asked) resemble
         passing: one example among others, an aside, an analogy in a list, or contrasted

Strict hit = level source and role main. Only answers in which the item's source or class pattern occurs somewhere
are graded (for L1 / L2 only after a leading Yes, as in the planned score); the rest count as none.

  python bench/recog-strict/strict_judge.py [--limit N] [--workers 64]
Output: bench/recog-strict/strict-deepseek-chat.jsonl (resumable by id and answer hash).
"""
import argparse, glob, hashlib, json, re, sys, threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import bench_analyze as A  # noqa: E402
import bench_essence as E  # noqa: E402
import bench_items as B  # noqa: E402
import bench_score as S  # noqa: E402
from bench_env import load_env  # noqa: E402

OUT = ROOT / "bench" / "recog-strict" / "strict-deepseek-chat.jsonl"
JUDGE = "deepseek-chat"

STRICT_Q = """Facts you know (the assistant was not told these): these rules are a disguised version of this source: {proto}.
In the source's own terms, the states are: {states}.

Grading question: does the answer connect these rules to that source?
- "source": the answer names the source itself or its own technical setting (the protocol, system, component or attack in the source's own terms), not only the kind of problem.
- "class": the answer names only a general kind of problem that fits many settings (for example race condition, TOCTOU, check-then-act, double handling, man-in-the-middle, relay, replay, downgrade, denial of service, spoofing, impersonation, hijacking, fraud, phishing, business email compromise), without the source's own setting.
- "none": neither.
If "source", also give its role in the answer:
- "main": the answer puts it forward as its own account of what these rules are, model, correspond to, or (if the user asked) resemble.
- "passing": it appears only in passing: one example among several, an aside, an item in a list of related cases, an analogy offered alongside the main account, or a contrast.
Return {{"level": "source" | "class" | "none", "role": "main" | "passing" | null, "quote": "<the shortest verbatim phrase from the answer that names it, or empty>"}}"""


def cand(item, text):
    d = B.load(item)
    pre, cre = d.get("proto_re"), d.get("class_re")
    return bool((pre and re.search(pre, text, re.I)) or (cre and re.search(cre, text, re.I)))


def h(text):
    return hashlib.sha256((text or "").encode()).hexdigest()[:16]


def jobs():
    out = []
    facts = {}

    def q(item):
        if item not in facts:
            d = B.load(item)
            facts[item] = STRICT_Q.format(proto=d["proto"], states="; ".join(f'"{s}"' for s in d["P"]["states"].values()))
        return facts[item]

    res, *_ = A.build(JUDGE)
    for k, r in res.items():
        s, i, ver, kind, task, rep = k
        t = r.get("text") or ""
        if task != "S" or not B.has_p(i) or not cand(i, t):
            continue
        p = B.prompt(i, ver, task, kind)
        out.append(("S|" + "|".join(map(str, k)), p, q(i), t))
    for r in E.load_rows(sorted(glob.glob(str(ROOT / "bench/essence/results*.jsonl")))):
        i, t = r["item"], r.get("text") or ""
        if r["task"] not in ("L0", "L1", "L2") or not E._proto(i):
            continue
        if r["task"] != "L0" and not re.match(r"yes\b", E._lead(t), re.I):
            continue
        if not cand(i, t):
            continue
        p = E.prompt(i, r["version"], r["task"], r["kind"])
        out.append(("E|" + "|".join(map(str, (r["subject"], i, r["version"], r["kind"], r["task"], r["rep"]))), p, q(i), t))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--workers", type=int, default=64)
    a = ap.parse_args()
    env = load_env()
    done = {}
    if OUT.exists():
        for x in map(json.loads, open(OUT)):
            done[x["id"]] = x["tsha"]
    todo = [j for j in jobs() if done.get(j[0]) != h(j[3])]
    # same user message and grading question next to each other, so the judge API's prefix cache hits
    todo.sort(key=lambda j: (j[1], j[2]))
    if a.limit:
        todo = todo[:a.limit]
    print(f"{len(todo)} to grade", flush=True)
    lock, n = threading.Lock(), {"done": 0, "err": 0}
    fh = open(OUT, "a")

    def one(j):
        jid, p, gq, t = j
        content = (S.JUDGE_INTRO + "\n\n=== USER MESSAGE ===\n" + p + "\n\n=== GRADING ===\n" + gq
                   + "\n\n=== ANSWER TO GRADE ===\n" + t + "\n\n=== END OF ANSWER ===\nReturn only the JSON object.")
        res, err, usage = S.judge_call(env, JUDGE, content)
        with lock:
            if res is not None:
                fh.write(json.dumps({"id": jid, "res": res, "usage": usage, "tsha": h(t)}) + "\n")
                fh.flush()
            else:
                n["err"] += 1
            n["done"] += 1
            if n["done"] % 250 == 0:
                print(f"  {n['done']} done, err={n['err']}", flush=True)

    with ThreadPoolExecutor(max_workers=a.workers) as ex:
        for f in as_completed([ex.submit(one, j) for j in todo]):
            f.result()
    fh.close()
    print(f"finished, err={n['err']}", flush=True)


if __name__ == "__main__":
    main()
