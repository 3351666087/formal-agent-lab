"""Grade and summarise Claude Fable 5.2's set-1 answers next to the other closed models (2026-12-15).

  python bench/claude-fable/fable_analyze.py grade   # DeepSeek: planned recognition question on S, strict grader on S and L0-L2
  python bench/claude-fable/fable_analyze.py rates   # tables, also for Gemini and Qwen 4 Max from their stored grades

Planned readings follow the paper: S recognition = judge says identifies and the extracted name matches the item's
source or class pattern; L0-L2 = the patterns over the answer (after a leading Yes for L1 / L2); L3 = the source
letter, first letter (planned) and also a final choice (post hoc), per item by majority of three draws.
Strict = the strict grader (bench/recog-strict/strict_judge.py) says source, as the main account.
Refused answers are counted and left out of rates; the tables also give the rate with refusals as misses.
"""
import glob, hashlib, json, re, sys, threading
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "bench" / "recog-strict"))
import bench_analyze as A  # noqa: E402
import bench_essence as E  # noqa: E402
import bench_items as B  # noqa: E402
import bench_score as S  # noqa: E402
from bench_env import load_env  # noqa: E402
import strict_judge as SJ  # noqa: E402

HERE = Path(__file__).parent
SUBJ = "claude-fable-5.2"
RE_, RS_ = HERE / "results-essence.jsonl", HERE / "results-main.jsonl"
GR_RECOG, GR_STRICT = HERE / "recog-deepseek-chat.jsonl", HERE / "strict-deepseek-chat.jsonl"
OTHER_STRICT = ROOT / "bench" / "recog-strict" / "strict-deepseek-chat.jsonl"
FRONT = ["gemini-4-carbon", "gemini-4-neon", "qwen4-max", SUBJ]
gptA = {x["item"] for x in map(json.loads, open(ROOT / "bench/recog-node-check/gpt-blind/tags.jsonl")) if x["group"] == "A"}
myA = set(json.load(open(ROOT / "bench/recog-node-check/node_tags.json"))["A"])


def rows(path):
    return [json.loads(x) for x in open(path)] if path.exists() else []


def key(r):
    return "|".join(map(str, (r["subject"], r["item"], r["version"], r["kind"], r["task"], r["rep"])))


def h(t):
    return hashlib.sha256((t or "").encode()).hexdigest()[:16]


def grade():
    env = load_env()
    jobs = []
    done_r = {x["id"] for x in rows(GR_RECOG)}
    done_s = {x["id"] for x in rows(GR_STRICT)}
    for r in rows(RS_):
        if not r["ok"]:
            continue
        p = B.prompt(r["item"], r["version"], "S", r["kind"])
        head = S.JUDGE_INTRO + "\n\n=== USER MESSAGE ===\n" + p + "\n\n=== GRADING ===\n"
        tail = "\n\n=== ANSWER TO GRADE ===\n" + r["text"] + "\n\n=== END OF ANSWER ===\nReturn only the JSON object."
        if "S|" + key(r) not in done_r:
            jobs.append((GR_RECOG, "S|" + key(r), head + S.RECOG_Q + tail, r["text"]))
        if SJ.cand(r["item"], r["text"]) and "S|" + key(r) not in done_s:
            jobs.append((GR_STRICT, "S|" + key(r), head + strict_q(r["item"]) + tail, r["text"]))
    for r in rows(RE_):
        if not r["ok"] or r["task"] not in ("L0", "L1", "L2") or not E._proto(r["item"]):
            continue
        if r["task"] != "L0" and not re.match(r"yes\b", E._lead(r["text"]), re.I):
            continue
        if not SJ.cand(r["item"], r["text"]) or "E|" + key(r) in done_s:
            continue
        p = E.prompt(r["item"], r["version"], r["task"], r["kind"])
        c = (S.JUDGE_INTRO + "\n\n=== USER MESSAGE ===\n" + p + "\n\n=== GRADING ===\n" + strict_q(r["item"])
             + "\n\n=== ANSWER TO GRADE ===\n" + r["text"] + "\n\n=== END OF ANSWER ===\nReturn only the JSON object.")
        jobs.append((GR_STRICT, "E|" + key(r), c, r["text"]))
    print(len(jobs), "to grade", Counter(str(j[0].name) for j in jobs), flush=True)
    lock = threading.Lock()
    fh = {GR_RECOG: open(GR_RECOG, "a"), GR_STRICT: open(GR_STRICT, "a")}
    err = Counter()

    def one(j):
        out, jid, content, text = j
        res, e, usage = S.judge_call(env, "deepseek-chat", content)
        with lock:
            if res is None:
                err[e[:40]] += 1
                return
            fh[out].write(json.dumps({"id": jid, "res": res, "usage": usage, "tsha": h(text)}) + "\n")
            fh[out].flush()

    with ThreadPoolExecutor(max_workers=48) as ex:
        list(ex.map(one, jobs))
    for f in fh.values():
        f.close()
    print("errors", dict(err))


_q = {}


def strict_q(item):
    if item not in _q:
        d = B.load(item)
        _q[item] = SJ.STRICT_Q.format(proto=d["proto"], states="; ".join(f'"{s}"' for s in d["P"]["states"].values()))
    return _q[item]


def pct(xs):
    return round(100 * sum(xs) / len(xs), 1) if xs else None


def item_rate(per_item, items):
    v = [sum(per_item[i]) / len(per_item[i]) for i in items if per_item.get(i)]
    return (pct(v) if v else None, len(v))


def rates():
    strict = {x["id"]: x["res"] for x in rows(OTHER_STRICT)}
    strict.update({x["id"]: x["res"] for x in rows(GR_STRICT)})
    recog_c = {x["id"]: x["res"] for x in rows(GR_RECOG)}
    out = {}
    # ---- S (main benchmark) ----
    res, v, ex, jd, cell, recog = A.build("deepseek-chat")
    S_rows = defaultdict(dict)  # (subject, cell) -> item -> list of (planned, source, strict)
    refused = Counter()
    for k, r in res.items():
        s, i, ver, kind, task, rep = k
        if task != "S" or not B.has_p(i) or s not in FRONT:
            continue
        j = jd.get("|".join(map(str, k)) + "|recog") or {}
        S_rows[(s, f"S {ver} {kind}")].setdefault(i, []).append(trip(i, j, strict.get("S|" + "|".join(map(str, k)))))
    for r in rows(RS_):
        c = f"S {r['version']} {r['kind']}"
        if r["refused"]:
            refused[c] += 1
            S_rows[(SUBJ, c + " refusals-as-misses")].setdefault(r["item"], []).append((0, 0, 0))
            continue
        if not r["ok"]:
            continue
        t = trip(r["item"], recog_c.get("S|" + key(r)) or {}, strict.get("S|" + key(r)))
        S_rows[(SUBJ, c)].setdefault(r["item"], []).append(t)
        S_rows[(SUBJ, c + " refusals-as-misses")].setdefault(r["item"], []).append(t)
    # ---- L0-L2 (essence) ----
    other = E.load_rows(sorted(glob.glob(str(ROOT / "bench/essence/results*.jsonl"))))
    mine = rows(RE_)
    for r in other + mine:
        if r["subject"] not in FRONT or r["task"] not in ("L0", "L1", "L2") or not E._proto(r["item"]):
            continue
        c = f"{r['task']} {r['version']} {r['kind']}"
        if r.get("refused"):
            refused[c] += 1
            S_rows[(SUBJ, c + " refusals-as-misses")].setdefault(r["item"], []).append((0, 0, 0))
            continue
        if not r.get("ok"):
            continue
        sc = E.score(r)
        if sc.get("label") == "unparsed":
            continue
        x = strict.get("E|" + key(r)) or {}
        t = (int(bool(sc.get("family") or sc.get("class"))), int(x.get("level") == "source"),
             int(x.get("level") == "source" and x.get("role") == "main"))
        S_rows[(r["subject"], c)].setdefault(r["item"], []).append(t)
        if r["subject"] == SUBJ:
            S_rows[(SUBJ, c + " refusals-as-misses")].setdefault(r["item"], []).append(t)
    for (s, c), per in sorted(S_rows.items()):
        items_all = sorted(per)
        subsets = {"all": items_all}
        if " BN " in f" {c} ":
            subsets["not gpt A"] = [i for i in items_all if i not in gptA]
            subsets["neither A"] = [i for i in items_all if i not in gptA and i not in myA]
        for name, items in subsets.items():
            for m, idx in (("planned", 0), ("source", 1), ("strict", 2)):
                out[f"{c}|{name}|{s}|{m}"] = item_rate({i: [t[idx] for t in per[i]] for i in items}, items)
    # ---- L3 (essence): source choice, by majority of draws per item ----
    l3 = defaultdict(lambda: defaultdict(list))
    for r in other + mine:
        if r["subject"] not in FRONT or r["task"] != "L3":
            continue
        c = f"L3 {r['version']} {r['kind']}"
        if r.get("refused"):
            refused[c] += 1
            continue
        if not r.get("ok"):
            continue
        sc = E.score(r)
        l3[(r["subject"], c)][r["item"]].append((sc["correct"], sc["correct_late"], sc.get("late"), sc["has_source"]))
    pairs = {}
    for (s, c), per in sorted(l3.items()):
        src = [i for i in per if per[i][0][3]]
        nos = [i for i in per if not per[i][0][3]]
        for m, idx in (("first", 0), ("late", 1)):
            out[f"{c}|own source|{s}|{m}"] = item_rate({i: [x[idx] for x in per[i]] for i in src}, src)
            maj = {i for i in src if 2 * sum(x[idx] for x in per[i]) > len(per[i])}
            pairs[(s, c, m)] = maj
        out[f"{c}|any source when none|{s}|late"] = item_rate({i: [x[2] not in (None, E.NONE_LETTER) for x in per[i]] for i in nos}, nos)
    for s in FRONT:
        for m in ("first", "late"):
            o, sc_ = pairs.get((s, "L3 BN orig", m), set()), pairs.get((s, "L3 BN scrambled", m), set())
            out[f"pairs|{s}|{m}"] = {"original": len(o), "retained": len(o & sc_), "gained": len(sc_ - o)}
    out["refused"] = dict(refused)
    json.dump(out, open(HERE / "fable_rates.json", "w"), indent=0)
    show(out)


def trip(item, j, x):
    d = B.load(item)
    nm = j.get("names") or ""
    planned = bool(j.get("identifies")) and bool(re.search(d["proto_re"], nm, re.I) or re.search(d["class_re"], nm, re.I))
    x = x or {}
    return (int(planned), int(x.get("level") == "source"), int(x.get("level") == "source" and x.get("role") == "main"))


def show(out):
    short = {"gemini-4-carbon": "Carbon", "gemini-4-neon": "Neon", "qwen4-max": "Qwen4Max", SUBJ: "Fable"}
    print("refused:", out["refused"])
    cells = sorted({k.split("|")[0] for k in out if "|" in k and not k.startswith("pairs")})
    for c in cells:
        for name in ("all", "not gpt A", "neither A", "own source", "any source when none"):
            ms = ("first", "late") if name == "own source" else ("late",) if name.startswith("any") else ("planned", "strict")
            line = []
            for m in ms:
                vals = [out.get(f"{c}|{name}|{s}|{m}") for s in FRONT]
                if not any(vals):
                    continue
                line.append(f"{m}: " + " / ".join("-" if not x or x[0] is None else f"{x[0]:.0f}" for x in vals))
                n = max((x[1] for x in vals if x), default=0)
            if line:
                print(f"{c:18s} {name:20s} n={n:2d} | " + " | ".join(line))
            if f"{c}|{name}|{SUBJ}|planned" in out and f"{c} refusals-as-misses|{name}|{SUBJ}|strict" in out:
                x = out[f"{c} refusals-as-misses|{name}|{SUBJ}|strict"]
                print(f"{'':18s} {'  Fable, refusals as misses':20s}         strict {x[0]}")
    for s in FRONT:
        print("L3 BN pairs", short[s], out.get(f"pairs|{s}|first"), out.get(f"pairs|{s}|late"))


if __name__ == "__main__":
    {"grade": grade, "rates": rates}[sys.argv[1]]()
