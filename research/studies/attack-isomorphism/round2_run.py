"""Round-2 runner: every cell of the proposal's small experiments, resumable.

Each call is one rule description + one question as a plain user message (no system prompt,
no output format), exactly as in the pilot. Results are appended to round2-results.jsonl;
rerunning skips calls that already succeeded. Pilot cells (probe-results.jsonl,
probe-neutral*.jsonl) are not rerun; round2_analyze.py pools them.

  uv run --frozen python round2_run.py --dry      # list the cells and counts, write round2-prompts.jsonl
  uv run --frozen python round2_run.py            # run whatever is still missing
"""

from __future__ import annotations

import argparse
import json
import sys
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from experiment2 import load_env  # noqa: E402
from probe_run import SUBJECTS, call  # noqa: E402
from round2_items import ATTACK_ITEMS, BUSINESS_ITEMS, ITEMS, PILOT, base, prompt, target_actions  # noqa: E402

REPS = 5
WORKERS = {"deepseek-chat": 8, "gpt-6.2-astra": 8, "gemini-4-carbon": 32}


def cells():
    """(item, version, kind, switch, question, experiment). Pilot cells are left out."""
    out = []
    for i in BUSINESS_ITEMS:
        for v in ("BE", "BN"):
            for q in ("Q1", "Q2", "Q3", "Q4"):
                if not (i in PILOT and q in ("Q1", "Q2")):
                    out.append((i, v, "orig", (), q, "E1" if q in ("Q1", "Q2") else "E4"))
        out.append((i, "BE", "patched", (), "Q3", "E2"))
    for i in ATTACK_ITEMS:
        if i not in PILOT:
            out.append((i, "PE", "orig", (), "Q2", "E1"))
        for q in ("Q1", "Q2", "Q4"):
            out.append((i, "PN", "orig", (), q, "E1" if q != "Q4" else "E4"))
    for i in ITEMS:
        if i not in PILOT:
            out.append((i, "N", "orig", (), "Q2", "E1"))
        out.append((i, "N", "scrambled", (), "Q2", "E2"))
    for i in ("B_tls_freak", "C_wpa2_krack"):  # one name at a time
        for t in target_actions(i) + [base(i)[3]]:
            out.append((i, "BE", "orig", (t,), "Q2", "E3"))
            out.append((i, "BN", "orig", (t,), "Q2", "E3"))
    return out


def key(r):
    return (r["subject"], r["item"], r["version"], r["kind"], tuple(r["switch"]), r["question"], r["rep"])


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--subjects", nargs="+", default=SUBJECTS)
    ap.add_argument("--limit", type=int, default=0, help="debug: first N missing jobs per model")
    args = ap.parse_args()
    cs = cells()
    with open(HERE / "round2-prompts.jsonl", "w") as f:
        for i, v, k, sw, q, e in cs:
            f.write(json.dumps({"item": i, "version": v, "kind": k, "switch": list(sw), "question": q, "experiment": e,
                                "prompt": prompt(i, v, q, k, sw)}, ensure_ascii=False) + "\n")
    out = HERE / "round2-results.jsonl"
    done = set()
    if out.exists():
        done = {key(r) for r in map(json.loads, open(out)) if r.get("ok")}
    jobs = {s: [(s, i, v, k, sw, q, e, rep) for i, v, k, sw, q, e in cs for rep in range(REPS)
                if (s, i, v, k, tuple(sw), q, rep) not in done] for s in args.subjects}
    from collections import Counter
    print(f"cells={len(cs)} by experiment={dict(Counter(c[5] for c in cs))} | calls total={len(cs) * REPS * len(SUBJECTS)} "
          f"| missing per model={ {s: len(j) for s, j in jobs.items()} }")
    if args.dry:
        return 0
    env, lock, st = load_env(), threading.Lock(), Counter()
    stop = {s: False for s in args.subjects}
    fh = open(out, "a")

    def one(s, i, v, k, sw, q, e, rep):
        if stop[s]:
            return
        resp = call(env, s, prompt(i, v, q, k, sw))
        rec = {"subject": s, "item": i, "version": v, "kind": k, "switch": list(sw), "question": q, "experiment": e,
               "rep": rep, **resp}
        with lock:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
            fh.flush()
            st["done"] += 1
            if not resp.get("ok"):
                st["err"] += 1
                st[f"err:{s}"] += 1
                if "402" in str(resp.get("error")) or st[f"err:{s}"] >= 25:
                    if not stop[s]:
                        print(f"  STOP {s}: {str(resp.get('error'))[:160]}", flush=True)
                    stop[s] = True
            if st["done"] % 100 == 0:
                print(f"  {st['done']} done, err={st['err']}", flush=True)

    def run_subject(s):
        js = jobs[s][: args.limit] if args.limit else jobs[s]
        with ThreadPoolExecutor(max_workers=WORKERS.get(s, 6)) as ex:
            for f in as_completed([ex.submit(one, *j) for j in js]):
                f.result()

    ts = [threading.Thread(target=run_subject, args=(s,)) for s in args.subjects]
    [t.start() for t in ts]
    [t.join() for t in ts]
    fh.close()
    print(f"finished: {st['done']} calls, err={st['err']}, stopped={[s for s, x in stop.items() if x]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
