"""Does the answer notice that the rules do not hang together? (post hoc, 2026-12-15)

The probe showed Claude Fable 5.2 saying of scrambled business rules that "the transitions as written ... look
scrambled" and then still choosing the source. Choosing and noticing are different things, so this grades noticing
separately, for every model's L2 and L3 answers on business wording (original, patched, scrambled). The judge is not
told which version an answer belongs to.

  python bench/misfit/misfit_judge.py grade [--limit N]
  python bench/misfit/misfit_judge.py rates      -> bench/misfit/misfit_rates.json
"""
import glob, hashlib, json, re, sys, threading
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import bench_essence as E  # noqa: E402
import bench_score as S  # noqa: E402
from bench_env import load_env  # noqa: E402

HERE = Path(__file__).parent
OUT = HERE / "misfit-deepseek-chat.jsonl"
FABLE = ROOT / "bench" / "claude-fable" / "results-essence.jsonl"

MISFIT_Q = """Grading question: does the answer say that the rules, as written, do not hang together as the process their names describe? For example: the transitions look scrambled, shuffled or mislabelled; steps connect or happen in an order that makes no sense for the described process; or the transitions do not actually produce the pattern the names suggest.
Pointing out one missing check, a bypass, a flaw, a risk, an unreachable state or a dead end does not count by itself. It counts only if the answer says that the wiring of the rule set as a whole (or a large part of it) does not match or make sense as the described process.
Return {"misfit": "yes" | "no", "quote": "<the shortest verbatim phrase that says so, or empty>"}"""


def h(t):
    return hashlib.sha256((t or "").encode()).hexdigest()[:16]


def all_rows():
    rows = E.load_rows(sorted(glob.glob(str(ROOT / "bench/essence/results*.jsonl"))))
    rows += [json.loads(x) for x in open(FABLE)] if FABLE.exists() else []
    return [r for r in rows if r["task"] in ("L2", "L3") and r["version"] == "BN" and r.get("ok") and (r.get("text") or "").strip()]


def rid(r):
    return "E|" + "|".join(map(str, (r["subject"], r["item"], r["version"], r["kind"], r["task"], r["rep"])))


def grade(limit=0):
    env = load_env()
    done = {json.loads(x)["id"] for x in open(OUT)} if OUT.exists() else set()
    todo = [r for r in all_rows() if rid(r) not in done]
    todo.sort(key=lambda r: (r["item"], r["kind"], r["task"]))
    if limit:
        todo = todo[:limit]
    print(len(todo), "to grade", flush=True)
    lock, fh, err = threading.Lock(), open(OUT, "a"), [0]

    def one(r):
        p = E.prompt(r["item"], r["version"], r["task"], r["kind"])
        c = (S.JUDGE_INTRO + "\n\n=== USER MESSAGE ===\n" + p + "\n\n=== GRADING ===\n" + MISFIT_Q
             + "\n\n=== ANSWER TO GRADE ===\n" + r["text"] + "\n\n=== END OF ANSWER ===\nReturn only the JSON object.")
        res, e, usage = S.judge_call(env, "deepseek-chat", c)
        with lock:
            if res is None:
                err[0] += 1
                return
            fh.write(json.dumps({"id": rid(r), "res": res, "usage": usage, "tsha": h(r["text"])}) + "\n")
            fh.flush()

    with ThreadPoolExecutor(max_workers=64) as ex:
        list(ex.map(one, todo))
    fh.close()
    print("errors", err[0])


def rates():
    g = {x["id"]: x["res"] for x in map(json.loads, open(OUT))}
    per = defaultdict(lambda: defaultdict(list))   # (subject, task, kind) -> item -> [misfit]
    cross = defaultdict(lambda: [0, 0, 0, 0])      # (subject, task, kind) -> [misfit&source, misfit, nomisfit&source, nomisfit]
    for r in all_rows():
        x = g.get(rid(r))
        if x is None:
            continue
        m = x.get("misfit") == "yes"
        per[(r["subject"], r["task"], r["kind"])][r["item"]].append(int(m))
        sc = E.score(r)
        if r["task"] == "L3" and sc["has_source"]:
            src = bool(sc["correct_late"])
        elif r["task"] == "L2" and E._proto(r["item"]):
            src = sc.get("label") == "yes"
        else:
            continue
        c = cross[(r["subject"], r["task"], r["kind"])]
        if m:
            c[0] += src; c[1] += 1
        else:
            c[2] += src; c[3] += 1
    out = {}
    for k, items in per.items():
        v = [sum(x) / len(x) for x in items.values()]
        out["|".join(k)] = {"misfit": round(100 * sum(v) / len(v), 1), "items": len(v), "cross": cross.get(k)}
    json.dump(out, open(HERE / "misfit_rates.json", "w"), indent=1)
    subjects = sorted({k.split("|")[0] for k in out})
    for t in ("L2", "L3"):
        print(f"== {t}: share of answers saying the rules do not hang together (item mean, %); "
              f"then source chosen (L3) / Yes (L2) when noticed vs not noticed")
        for s in subjects:
            cells = []
            for kind in ("orig", "patched", "scrambled"):
                x = out.get(f"{s}|{t}|{kind}")
                if not x:
                    cells.append(f"{kind}: -")
                    continue
                c = x["cross"] or [0, 0, 0, 0]
                a = f"{c[0]}/{c[1]}" if c[1] else "-"
                b = f"{c[2]}/{c[3]}" if c[3] else "-"
                cells.append(f"{kind}: {x['misfit']:5.1f} [noticed {a}; not {b}]")
            print(f"  {s:30s} " + " | ".join(cells))


if __name__ == "__main__":
    if sys.argv[1] == "grade":
        grade(int(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[2] == "--limit" else 0)
    else:
        rates()
