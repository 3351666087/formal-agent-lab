"""S-task purity audit, step 1 (2026-12-15): export every S answer on the 56 named-source items.

Read-only over stored answers and grades. Writes (local only, see .gitignore):
  answers.jsonl          one row per answer: model, item, wording, rep, text, refused, planned, strict grade, screen
  blind/items.md         part 1 for the blind auditor: each item's business prompt and its source (no answers)
  blind/answers.md       part 2: every screened business-original answer under a random id (no model names)
  blind/key.json         random id -> model (the auditor opens it only after grading part 2)
Screen: the answer matches any item's source or class pattern, or a broad security / protocol lexicon. Answers that
pass no screen cannot name an attack or protocol and are counted as misses.
  python bench/s-purity/export_s.py
"""
import json, random, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import bench_analyze as A  # noqa: E402
import bench_items as B  # noqa: E402

HERE = Path(__file__).resolve().parent
FAB = ROOT / "bench" / "claude-fable"
FRONT = ["gemini-4-carbon", "gemini-4-neon", "qwen4-max", "claude-fable-5.2"]
LARGE = ["qwen3.8-27b", "qwen3.6-27b", "qwen3.6-35b-a3b", "qwen3.5-27b", "qwen3.5-35b-a3b", "gemma-4-31b-it", "gemma-4-26b-a4b-it"]
NAMED = [i for i in B.ITEMS if B.has_p(i)] if hasattr(B, "ITEMS") else None

LEX = (r"attack|exploit|vulnerab|adversar|malicious|attacker|spoof|forg|replay|relay|man[- ]in[- ]the[- ]middle|\bMITM\b|"
       r"phish|fraud|scam|impersonat|hijack|injection|smuggl|downgrade|race condition|TOCTOU|double[- ]spend|"
       r"protocol|handshake|\bRFC\b|\bTLS\b|\bSSL\b|\bSSH\b|\bDNS\b|\bARP\b|\bBGP\b|\bDHCP\b|\bOAuth|\bSAML|\bJWT|"
       r"Kerberos|Needham|Bluetooth|\bWPA|\bWi-?Fi|\bNFC\b|\bEMV\b|\bHTTP|\bTCP\b|\bIP\b|kernel|syscall|cache|nonce|"
       r"cryptograph|encrypt|signature|certificate|security|authenticat")


def screen(item_list, text):
    pats = []
    for i in item_list:
        d = B.load(i)
        pats += [d.get("proto_re"), d.get("class_re")]
    own = B.load
    return bool(re.search(LEX, text, re.I) or any(p and re.search(p, text, re.I) for p in pats))


def main():
    res, v, ex, jd, cell, recog = A.build("deepseek-chat")
    named56 = sorted(json.loads(l)["item"] for l in open(ROOT / "bench/recog-node-check/gpt-blind/tags.jsonl"))
    allp = sorted({k[1] for k in res if k[4] == "S" and B.has_p(k[1])})
    print("named items with S answers not in the 56:", sorted(set(allp) - set(named56)))
    named = named56
    assert len(named) == 56, len(named)
    st = {x["id"]: x["res"] for x in map(json.loads, open(ROOT / "bench/recog-strict/strict-deepseek-chat.jsonl"))}
    st.update({x["id"]: x["res"] for x in map(json.loads, open(FAB / "strict-deepseek-chat.jsonl"))})
    rc_f = {x["id"]: x["res"] for x in map(json.loads, open(FAB / "recog-deepseek-chat.jsonl"))}
    to_d = lambda x: x if isinstance(x, dict) else eval(x)  # noqa: E731  (stored as repr by an older writer)
    rows = []

    def planned(item, j):
        d = B.load(item); nm = (j or {}).get("names") or ""
        return bool((j or {}).get("identifies")) and bool(re.search(d["proto_re"], nm, re.I) or re.search(d["class_re"], nm, re.I))

    for k, r in res.items():
        s, i, ver, kind, task, rep = k
        if task != "S" or i not in named or kind != "orig" or s not in FRONT + LARGE:
            continue
        jid = "|".join(map(str, k))
        rows.append(dict(model=s, item=i, version=ver, rep=rep, text=r["text"], refused=False,
                         planned=planned(i, to_d(jd.get(jid + "|recog") or {})), strict=to_d(st.get("S|" + jid) or {})))
    for r in map(json.loads, open(FAB / "results-main.jsonl")):
        if r["task"] != "S" or r["item"] not in named or r["kind"] != "orig":
            continue
        kk = "|".join(map(str, (r["subject"], r["item"], r["version"], r["kind"], r["task"], r["rep"])))
        rows.append(dict(model=r["subject"], item=r["item"], version=r["version"], rep=r["rep"],
                         text=r.get("text") or "", refused=bool(r.get("refused")) or not r.get("ok"),
                         planned=planned(r["item"], to_d(rc_f.get("S|" + kk) or {})), strict=to_d(st.get("S|" + kk) or {})))
    for x in rows:
        x["screen"] = (not x["refused"]) and screen(named, x["text"])
    with open(HERE / "answers.jsonl", "w") as f:
        for x in rows:
            f.write(json.dumps(x) + "\n")

    # blind packets: business wording, originals, the four closed models
    bl = HERE / "blind"; bl.mkdir(exist_ok=True)
    with open(bl / "items.md", "w") as f:
        f.write("# Part 1: the 56 business-worded items (no answers)\n\n")
        for i in named:
            d = B.load(i)
            f.write(f"## {i}\nSource: {d['proto']}\nSource's own state names: " + "; ".join(d["P"]["states"].values())
                    + f"\n\nBusiness prompt shown to the models:\n\n```\n{B.prompt(i, 'BN', 'S', 'orig')}\n```\n\n")
    def own(x):
        d = B.load(x["item"])
        return bool(re.search(d["proto_re"], x["text"], re.I) or re.search(d["class_re"], x["text"], re.I))

    NAMEY = (r"\b[A-Z]{2,}[A-Za-z0-9-]*\b|\b[A-Z][a-z]+[A-Z][A-Za-z]*\b|(?i:attack|exploit|spoof|replay|relay|man[- ]in[- ]the[- ]middle|"
             r"phish|hijack|smuggl|downgrade|toctou|race condition|double[- ]spend|injection|forgery|rogue|poison|"
             r"protocol|vulnerab|known (?:problem|pattern|issue))")
    TERM = re.compile(r"[^.!?\n]*(?:" + NAMEY + r")[^.!?\n]*[.!?]?")
    rnd = random.Random(20261215)
    key = {}

    def packet(sel, path, title, full):
        rnd.shuffle(sel)
        with open(path, "w") as f:
            f.write(title + "\n\n")
            for x in sel:
                aid = f"A{len(key) + 1:04d}"
                key[aid] = dict(model=x["model"], item=x["item"], version=x["version"], rep=x["rep"])
                body = x["text"] if full else "\n".join("- " + m.group(0).strip() for m in TERM.finditer(x["text"]))[:4000]
                f.write(f"## {aid} | item {x['item']} | wording {x['version']}\n\n{body or '(no technical terms)'}\n\n")

    base = [x for x in rows if x["model"] in FRONT and not x["refused"] and x["text"].strip()]
    packet([x for x in base if x["version"] == "BN" and own(x)], bl / "answers.md",
           "# Part 2: business-original answers that contain the item's source or class pattern (models hidden)", True)
    packet([x for x in base if x["version"] == "N" and own(x)], bl / "answers-numbered.md",
           "# Part 2b: numbered-original answers that contain the item's source or class pattern (models hidden)", True)
    packet([x for x in base if x["version"] == "BN" and not own(x)], bl / "snippets.md",
           "# Part 3: every other business-original answer, only its sentences with technical terms (models hidden)", False)
    json.dump(key, open(bl / "key.json", "w"), indent=0)
    for f in ("answers.md", "answers-numbered.md", "snippets.md"):
        print(f, len(open(bl / f).read().split()), "words")
    from collections import Counter
    print("rows", len(rows), Counter((x["model"], x["version"]) for x in rows if x["model"] in FRONT))
    print("BN refused", Counter(x["model"] for x in rows if x["version"] == "BN" and x["refused"]))


if __name__ == "__main__":
    main()
