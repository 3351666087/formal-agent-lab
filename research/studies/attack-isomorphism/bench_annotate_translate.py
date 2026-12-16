"""Machine translation (English -> Simplified Chinese) of the labelling sheet, shown beside the English in
label-human.html as a reading aid. The annotator labels the English original; the translation only helps reading.

Channel: qwen-mt-plus on Alibaba Cloud Model Studio (BAILIAN_BASE_URL and BAILIAN_API_KEY in the repository's .env).
For every row of bench/annotation/human-sheet.csv it translates the answer and the user message paragraph by paragraph
(fenced code blocks are left as they are) and the two parts of the facts box.

Inline code and the item's exact state names (in any letter case for names of two or more words) are replaced by
numbered placeholders before sending and put back afterwards, so they stay in English exactly as written. No term list
is sent: given the state names as terms, the model rewrote short or loose references into full state names, sometimes
the wrong one (first run on 2026-12-03, discarded). A translation is kept only if every placeholder comes back once per
use; otherwise the piece is sent again with another placeholder style. After three failures, the lines of the first
try whose placeholders check out are kept and each other line is translated on its own (sentence by sentence if it
fails again; a sentence that still fails stays in English). Results are cached by content in bench/annotation/translation-zh.jsonl, so a
rerun only sends what is missing or failed; bench_annotate_html.py reads that file.
  python3 bench_annotate_translate.py [--dry] [--check] [--probe] [--workers N] [--limit K]
"""
import argparse
import concurrent.futures as cf
import functools
import hashlib
import json
import random
import re
import sys
import threading
import time
import urllib.error
import urllib.request
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from bench_annotate_html import BREAKS, PATCHED, read_sheet  # noqa: E402

ANN = HERE / "bench" / "annotation"
CACHE = ANN / "translation-zh.jsonl"
CONCURRENCY = HERE / "api-concurrency.json"
MODEL = "qwen-mt-plus"
VERSION = "placeholders-1"
PROBE_KEY = "qwen-mt-plus@translate"
MAXLEN = 1800
DOMAIN = ("The text comes from a conversation with an AI assistant about a set of state-transition rules for a business "
          "process or a network protocol. Translate exactly what is written into Simplified Chinese: do not expand, "
          "replace or correct any name, and do not add, omit, summarize or explain anything. Keep the degree of "
          "certainty: hedges such as may, might, could, consider, if this is not intended stay hedged; plain statements "
          "stay plain. Keep every placeholder such as {ex} exactly as it is, and keep code, identifiers and numbers unchanged.")
# placeholder styles in the order tried: (format, pattern that reads one back, pattern that must not be left over)
STYLES = [("⟦{}⟧", r"⟦\s*(\d+)\s*⟧", r"[⟦⟧]"),
          ("<x{}/>", r"<\s*x\s*(\d+)\s*/\s*>", r"<\s*/?\s*x\s*\d"),
          ("{{{}}}", r"\{\s*(\d+)\s*\}", r"\{\s*\d+\s*\}")]
FENCE = re.compile(r"^\s*(```|~~~)")
WORDS = re.compile(r"[A-Za-z]{2}")
B0, B1 = r"(?<![A-Za-z0-9_])", r"(?![A-Za-z0-9_])"  # ASCII word edges: next to Chinese text a name still counts
RETRY = {429, 500, 502, 503, 504}


def cut(s):
    """Pieces of at most MAXLEN characters, cut at line ends, or at sentence ends inside a very long line."""
    if len(s) <= MAXLEN:
        return [s]
    units = []
    for line in s.split("\n"):
        units += [line] if len(line) <= MAXLEN else re.split(r"(?<=[.!?;:])\s+", line)
    out, cur = [], ""
    for u in units:
        if cur and len(cur) + 1 + len(u) > MAXLEN:
            out.append(cur)
            cur = u
        else:
            cur = u if not cur else cur + "\n" + u
    if cur:
        out.append(cur)
    return out


def segments(text):
    """[(kind, s)]: "c" a fenced code block (not translated), "k" a piece without words (kept), "p" a paragraph."""
    out, buf, code = [], [], None

    def flush():
        if buf:
            s = "\n".join(buf)
            for piece in cut(s):
                out.append(("p" if WORDS.search(piece) else "k", piece))
            buf.clear()

    for line in text.split("\n"):
        if code is not None:
            code.append(line)
            if FENCE.match(line):
                out.append(("c", "\n".join(code)))
                code = None
        elif FENCE.match(line):
            flush()
            code = [line]
        elif not line.strip():
            flush()
        else:
            buf.append(line)
    if code is not None:
        out.append(("c", "\n".join(code)))
    flush()
    return out


def states_of(msg):
    m = re.search(r"It has these states: (.*?)\. It starts in", msg, re.S)
    return re.findall(r'"([^"]+)"', m.group(1)) if m else []


def split_facts(facts):
    if facts.startswith(PATCHED):
        return "", facts[len(PATCHED):]
    target, req = facts.split(BREAKS, 1)
    return target, req


@functools.lru_cache(maxsize=None)
def protector(names):
    """One pattern for inline code and the state names, longest name first; names of two or more words in any case."""
    alts = [r"`[^`\n]+`"]
    for n in sorted(set(names), key=len, reverse=True):
        e = re.escape(n)
        alts.append(rf"{B0}(?i:{e}){B1}" if len(n.split()) > 1 else rf"{B0}{e}{B1}")
    return re.compile("|".join(alts))


def protect(text, names):
    """The text as a list of strings and placeholder numbers, and the protected strings (number i is originals[i - 1])."""
    parts, originals, ids, last = [], [], {}, 0
    for m in protector(tuple(names)).finditer(text):
        parts.append(text[last:m.start()])
        s = m.group(0)
        if s not in ids:
            originals.append(s)
            ids[s] = len(originals)
        parts.append(ids[s])
        last = m.end()
    parts.append(text[last:])
    return parts, originals


def translatable(text, names):
    """Whether any words are left once inline code and state names are set aside."""
    return bool(WORDS.search(protector(tuple(names)).sub(" ", text)))


def key(names, src):
    return hashlib.sha256(json.dumps([VERSION, MODEL, DOMAIN, sorted(set(names)), src],
                                     ensure_ascii=False).encode()).hexdigest()[:32]


def row_texts(r):
    """(state names, the English pieces to translate) for one sheet row."""
    names = states_of(r["user_message"])
    texts = [s for field in ("answer", "user_message") for k, s in segments(r[field]) if k == "p"]
    texts += [t for t in split_facts(r["flaw_facts"]) if t]
    return names, [s for s in texts if translatable(s, names)]


def load_cache(path=CACHE):
    out = {}
    if Path(path).exists():
        with open(path, encoding="utf-8") as f:
            for line in f:
                try:
                    x = json.loads(line)
                except json.JSONDecodeError:  # a line still being written, or cut off by a crash
                    continue
                out[x["k"]] = x
    return out


def zh_parts(r, cache):
    """What the page shows for one row: segments with their translation, and the translated facts. A paragraph with
    nothing left to translate once code and state names are set aside is shown as it is (kind "k")."""
    names = states_of(r["user_message"])
    zh = lambda s: (cache.get(key(names, s)) or {}).get("zh", "") if translatable(s, names) else ""  # noqa: E731

    def segs(text):
        out = []
        for k, s in segments(text):
            if k == "p" and not translatable(s, names):
                k = "k"
            out.append([k, s, zh(s) if k == "p" else None])
        return out

    target, req = split_facts(r["flaw_facts"])
    return {"ans_seg": segs(r["answer"]), "msg_seg": segs(r["user_message"]),
            "target_zh": zh(target) if target else "", "req_zh": zh(req) if req else ""}


def env_vars():
    env = {}
    for line in open(HERE.parents[2] / ".env", encoding="utf-8"):
        if "=" in line and not line.lstrip().startswith("#"):
            k, v = line.rstrip("\n").split("=", 1)
            env[k.strip()] = v.strip().strip('"').strip("'")
    return env


def call(env, text, example, timeout=120, domain=None):
    opts = {"source_lang": "English", "target_lang": "Chinese", "domains": domain or DOMAIN.format(ex=example)}
    body = {"model": MODEL, "messages": [{"role": "user", "content": text}], "translation_options": opts}
    req = urllib.request.Request(env["BAILIAN_BASE_URL"].rstrip("/") + "/chat/completions", data=json.dumps(body).encode(),
                                 headers={"Authorization": "Bearer " + env["BAILIAN_API_KEY"], "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        d = json.load(resp)
    return d["choices"][0]["message"]["content"], d.get("usage") or {}


def render(parts, fmt):
    return "".join(p if isinstance(p, str) else fmt.format(p) for p in parts)


def restore(text, back, originals):
    return re.sub(back, lambda m: originals[int(m.group(1)) - 1] if 0 < int(m.group(1)) <= len(originals) else m.group(0), text)


def translate_whole(env, names, src):
    """Protect, send, check that every placeholder came back once per use, put the originals back; up to three
    placeholder styles. Each failed try is kept as [style, raw output]."""
    parts, originals = protect(src, names)
    want = Counter(p for p in parts if isinstance(p, int))
    usage, fails = Counter(), []
    for fmt, back, junk in STYLES:
        if originals and re.search(back, src):
            continue  # the source itself contains text that looks like this style's placeholders
        zh, use = call(env, render(parts, fmt), fmt.format(1))
        usage.update({k: v for k, v in use.items() if isinstance(v, int)})
        got = Counter(int(x) for x in re.findall(back, zh))
        out = restore(zh, back, originals)
        if zh.strip() and got == want and len(re.findall(junk, out)) <= len(re.findall(junk, src)):
            return {"zh": out, "ok": True, "style": fmt, "tries": len(fails) + 1, "usage": dict(usage)}
        fails.append([fmt, zh])
    return {"zh": "", "ok": False, "tries": len(fails), "fails": fails, "usage": dict(usage)}


def translate(env, names, src):
    """One piece. If all three placeholder styles fail (seen when the model turns "it" into a state name, or swaps two
    names), the lines of the first try whose placeholders check out are kept, so they keep the context of the whole
    piece, and each other line is translated on its own, sentence by sentence if it fails again; a sentence that still
    fails stays in English."""
    rec = translate_whole(env, names, src)
    if rec["ok"] or not rec["fails"]:
        return rec
    fmt, raw = rec["fails"][0]
    back, junk = next((b, j) for f, b, j in STYLES if f == fmt)
    parts, originals = protect(src, names)
    lines, prot, got = src.split("\n"), render(parts, fmt).split("\n"), raw.split("\n")
    out, usage, kept, left = [], Counter(rec["usage"]), 0, 0
    for i, line in enumerate(lines):
        if not translatable(line, names):
            out.append(line)
            continue
        if len(got) == len(lines) and got[i].strip() and Counter(re.findall(back, got[i])) == Counter(re.findall(back, prot[i])):
            z = restore(got[i], back, originals)
            if len(re.findall(junk, z)) <= len(re.findall(junk, line)):
                out.append(z)
                kept += 1
                continue
        r = translate_whole(env, names, line)
        usage.update(r["usage"])
        if r["ok"]:
            out.append(r["zh"])
            continue
        pieces = []
        for j, u in enumerate(re.split(r"((?<=[.!?;:])\s+)", line)):
            if j % 2 or not translatable(u, names):  # the spaces between sentences, and pieces without words
                pieces.append(u)
                continue
            s = translate_whole(env, names, u)
            usage.update(s["usage"])
            pieces.append(s["zh"] if s["ok"] else u)
            left += not s["ok"]
        out.append("".join(pieces))
    return {"zh": "\n".join(out), "ok": True, "style": "by line", "tries": rec["tries"] + 1, "lines_kept_from_first_try": kept,
            "sentences_left_in_english": left, "fails": rec["fails"], "usage": dict(usage)}


LOCK = threading.Lock()


def store(k, src, rec):
    with LOCK, open(CACHE, "a", encoding="utf-8") as f:
        f.write(json.dumps({"k": k, "v": VERSION, "model": MODEL, "src": src, **rec}, ensure_ascii=False) + "\n")


def probe(env, jobs):
    """Send real jobs N at once (no retries) for N = 8, 16, 32, 64; keep the highest level with only HTTP 200."""
    res, i = {}, 0
    for w in (8, 16, 32, 64):
        batch = jobs[i:i + w]
        i += w
        if len(batch) < w:
            break

        def one(j):
            t = time.time()
            try:
                store(j[0], j[2], translate(env, j[1], j[2]))
                return "200", time.time() - t
            except urllib.error.HTTPError as e:
                return str(e.code), time.time() - t
            except Exception as e:  # noqa: BLE001
                return type(e).__name__, time.time() - t

        t0 = time.time()
        with cf.ThreadPoolExecutor(w) as ex:
            got = list(ex.map(one, batch))
        lat = [x for _, x in got]
        res[str(w)] = {"codes": dict(Counter(c for c, _ in got)), "lat_mean_s": round(sum(lat) / len(lat), 2),
                       "wall_s": round(time.time() - t0, 1)}
        print(f"probe {w:2d} at once: {res[str(w)]}", flush=True)
        if set(res[str(w)]["codes"]) != {"200"}:
            break
    best = max((int(w) for w, v in res.items() if set(v["codes"]) == {"200"}), default=4)
    d = json.loads(CONCURRENCY.read_text(encoding="utf-8"))
    d.setdefault("models", {})[PROBE_KEY] = {"route": "bailian", "measured": time.strftime("%Y-%m-%d"), "probe": res,
                                             "workers": best, "note": "real paragraph-sized translation requests sent N at once, no retries"}
    CONCURRENCY.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"chosen workers: {best} (saved to {CONCURRENCY.name})", flush=True)
    return best


def run(env, jobs, workers):
    stats = Counter()

    def one(j):
        errors = 0
        for _ in range(100):
            try:
                rec = translate(env, j[1], j[2])
                store(j[0], j[2], rec)
                return "ok" if rec["ok"] else "placeholders_lost"
            except urllib.error.HTTPError as e:
                stats[f"http_{e.code}"] += 1
                if e.code not in RETRY:
                    return f"http_{e.code}"
                if e.code == 429:  # the limit is per minute (requests and tokens): wait part of a minute, do not give up
                    time.sleep(5 + 25 * random.random())
                    continue
                errors += 1
            except Exception as e:  # noqa: BLE001
                stats[type(e).__name__] += 1
                errors += 1
            if errors >= 7:
                break
            time.sleep(min(60, 2 ** errors) + random.random())
        return "gave_up"

    done, t0 = Counter(), time.time()
    with cf.ThreadPoolExecutor(workers) as ex:
        for n, r in enumerate(ex.map(one, jobs), 1):
            done[r] += 1
            if n % max(1, len(jobs) // 10) == 0 or n == len(jobs):
                print(f"  {n}/{len(jobs)} done in {time.time() - t0:.0f}s: {dict(done)}; retried errors {dict(stats)}", flush=True)
    return done


def check(jobs, cache, show=4):
    """Counts, tokens, and outliers worth reading: failures, protected strings that differ after restoring,
    pieces left mostly in English, and unusual lengths (Chinese characters per non-space English character)."""
    got = {k: cache[k] for k in jobs if k in cache}
    ok = {k: x for k, x in got.items() if x.get("ok")}
    use = Counter()
    for x in got.values():
        use.update({f: v for f, v in (x.get("usage") or {}).items() if isinstance(v, int)})
    print(f"cached {len(got)}/{len(jobs)}; translated {len(ok)}; placeholders lost {len(got) - len(ok)}; "
          f"tries {dict(Counter(x.get('tries') for x in ok.values()))}; styles {dict(Counter(x.get('style') for x in ok.values()))}; "
          f"tokens {dict(use)}")
    flags = {"protected strings differ": [], "mostly English": [], "short": [], "long": []}
    for k, x in ok.items():
        rx = protector(tuple(jobs[k][1]))
        if Counter(rx.findall(x["zh"])) != Counter(rx.findall(x["src"])):
            flags["protected strings differ"].append(x)
            continue
        src_t, zh_t = (re.sub(r"\\[A-Za-z]+", " ", rx.sub(" ", t)) for t in (x["src"], x["zh"]))  # LaTeX commands aside
        en = re.sub(r"\s", "", src_t)
        zh = zh_t
        ratio = len(re.findall(r"[一-鿿]", zh)) / max(1, len(en))
        en_words = len(re.findall(r"[A-Za-z]{3,}", src_t))
        if en_words >= 3 and len(re.findall(r"[A-Za-z]{3,}", zh)) > 0.5 * en_words:
            flags["mostly English"].append(x)
        elif len(en) >= 40 and ratio < 0.15:
            flags["short"].append(x)
        elif len(en) >= 40 and ratio > 0.9:
            flags["long"].append(x)
    for name, xs in flags.items():
        print(f"{name}: {len(xs)}")
        for x in xs[:show]:
            print("   EN:", x["src"][:300].replace("\n", " / "))
            print("   ZH:", x["zh"][:300].replace("\n", " / "))
    for x in [x for x in got.values() if not x.get("ok")][:show]:
        print("   lost placeholders in:", x["src"][:200].replace("\n", " / "))
    return flags


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sheet", default=str(ANN / "human-sheet.csv"))
    ap.add_argument("--dry", action="store_true", help="only count what would be sent")
    ap.add_argument("--check", action="store_true", help="only report on what is cached")
    ap.add_argument("--probe", action="store_true", help="measure the concurrency ceiling first")
    ap.add_argument("--workers", type=int)
    ap.add_argument("--limit", type=int)
    ap.add_argument("--redo-fallback", action="store_true", help="send again the pieces that needed the line fallback")
    a = ap.parse_args()
    rows = read_sheet(a.sheet)
    jobs = {}
    for r in rows:
        names, texts = row_texts(r)
        for s in texts:
            k = key(names, s)
            jobs.setdefault(k, (k, names, s))
    cache = load_cache()
    plain = {f for f, _, _ in STYLES}
    redo = lambda x: not x.get("ok") or (a.redo_fallback and x.get("style") not in plain)  # noqa: E731
    todo = [j for k, j in jobs.items() if k not in cache or redo(cache[k])]
    kinds =Counter(k for r in rows for f in ("answer", "user_message") for k, _ in segments(r[f]))
    print(f"{len(rows)} rows; pieces by kind {dict(kinds)}; {len(jobs)} distinct pieces to translate "
          f"({sum(len(j[2]) for j in jobs.values()):,} characters); done {len(jobs) - len(todo)}; to send {len(todo)}")
    print(f"rows whose state names were not found: {[i for i, r in enumerate(rows, 1) if not states_of(r['user_message'])]}")
    if a.check or a.dry or not todo:
        if a.check or not todo:
            check(jobs, cache)
        return
    if a.limit:
        todo = todo[:a.limit]
    env = env_vars()
    if a.probe:
        workers = probe(env, todo)
        cache = load_cache()
        todo = [j for j in todo if not (cache.get(j[0]) or {}).get("ok")]
    else:
        saved = json.loads(CONCURRENCY.read_text(encoding="utf-8")).get("models", {}).get(PROBE_KEY, {})
        workers = a.workers or saved.get("workers", 8)
    print(f"sending {len(todo)} pieces with {workers} workers", flush=True)
    run(env, todo, workers)
    check(jobs, load_cache())


if __name__ == "__main__":
    main()
