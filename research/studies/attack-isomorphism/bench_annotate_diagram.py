"""Rule diagrams for the labelling page: a reading aid added on 2026-12-03 at the annotator's request, before any label.

For each distinct user message in the labelling sheet, the states and rules ('- When in "X", if ..., it moves to /
stays in "Y".') are parsed and laid out with Graphviz (dot, left to right) as SVG: one diagram with the English rule
text on the arrows, and one with the Chinese text of the same rule taken from the page's translation
(translation-zh.jsonl), where each Chinese rule line is matched to its English rule by position and by the two state
names in it. State names stay in English on both, as in the translated text; the Chinese diagram adds a short Chinese
gloss under each name (qwen-mt-plus, cached in bench/annotation/state-names-zh.jsonl). The flawed rules and the state
they lead to are not drawn into the SVG; the page marks them from the row's facts.
  python3 bench_annotate_diagram.py [--sheet FILE] [--png DIR]   # translates missing glosses; --png writes previews
"""
import argparse
import concurrent.futures as cf
import hashlib
import html
import json
import random
import re
import subprocess
import sys
import threading
import time
import urllib.error
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bench_annotate_translate as T  # noqa: E402
from bench_annotate_html import read_sheet  # noqa: E402

GLOSS_CACHE = T.ANN / "state-names-zh.jsonl"
GLOSS_DOMAIN = ("Each numbered line is the name of one state in a business process or a network protocol. Translate "
                "each name into short, plain Simplified Chinese, one numbered line per name, with the same numbering and "
                "order. Translate exactly what the name says. Keep protocol abbreviations such as SYN, ACK, FIN, RST and TLS unchanged.")
RULE = re.compile(r'^- When in "([^"]+)", (.+), it (moves to|stays in) "([^"]+)"\.$')
TARGET = re.compile(r'when in "([^"]+)", (.+?), it (?:moves to|stays in) "([^"]+)"(?=; when in |\. The state these rules lead to is |\.?$)')
BAD = re.compile(r'The state these rules lead to is "([^"]+)"')
ZH_VERB = ("保持|停留|留在|转移|转入|转到|转至|转换到|转换为|进入|移至|移到|移动到|变为|切换到|切换至|回到|返回|迁移到|迁移至|过渡到")
ZH_RULE = re.compile(r'^-\s*当(?:处于|位于|在)?[“"]([^”"]+)[”"](?:状态)?时[，,]\s*(.+?)[，,]?\s*(?:则|就|它|便|将)?(?:会)?(?:仍)?'
                     rf'(?:{ZH_VERB})(?:在|于|到|至)?[“"]([^”"]+)[”"](?:状态)?。?$')
PALETTE = 12  # state colours on the page cycle through this many
CJK = re.compile(r"[⺀-鿿豈-﫿＀-￯　-〿]")
NO_LINE_START = set("，。、；：！？）》”’…")


def parse_rules(msg):
    """(states, index of the start state, rules); a rule is {s, d, ev, en}: source and target index, event, line."""
    states = T.states_of(msg)
    start = states.index(re.search(r'It starts in "([^"]+)"', msg).group(1))
    rules = []
    for line in msg.split("\n"):
        m = RULE.match(line)
        if m:
            rules.append({"s": states.index(m.group(1)), "d": states.index(m.group(4)), "ev": m.group(2), "en": line})
    assert rules and len(rules) == sum(line.startswith("- ") for line in msg.split("\n")), msg[:200]
    return states, start, rules


def flaw_of(target, states, rules):
    """Indices of the flawed rules and of the state they lead to (-1 when the row has none), from the row's facts."""
    if not target:
        return [], -1
    out = []
    for m in TARGET.finditer(target):
        s, ev, d = states.index(m.group(1)), m.group(2), states.index(m.group(3))
        k = [i for i, r in enumerate(rules) if (r["s"], r["d"], r["ev"]) == (s, d, ev)]
        assert k, ("flawed rule not found among the rules", m.group(0))
        out += k
    assert out, ("no flawed rule parsed", target[:200])
    b = BAD.search(target)
    return sorted(set(out)), (states.index(b.group(1)) if b else -1)


def zh_events(r, cache, states, rules):
    """The Chinese line and event of each rule, from the row's translated user message, or None if they do not match."""
    q = T.zh_parts(r, cache)
    lines = [ln.strip() for k, s, z in q["msg_seg"] if k == "p" and "- When in" in s and z
             for ln in z.split("\n") if ln.strip().startswith("-")]
    if len(lines) != len(rules):
        return None
    out = []
    for rule, ln in zip(rules, lines):
        m = ZH_RULE.match(ln)
        if not m or m.group(1) != states[rule["s"]] or m.group(3) != states[rule["d"]]:
            return None
        out.append((ln, m.group(2)))
    return out


def wrap(text, width):
    """Lines of at most `width` units (a CJK character counts 2), broken at spaces or between CJK characters."""
    lines, cur, w = [], "", 0
    for t in re.findall(r"\s+|" + CJK.pattern + r"|[^\s⺀-鿿豈-﫿＀-￯　-〿]+", text):
        if t.isspace():
            if cur:
                cur, w = cur + " ", w + 1
            continue
        tw = sum(2 if CJK.match(ch) else 1 for ch in t)
        if cur.strip() and w + tw > width and t not in NO_LINE_START:
            lines.append(cur.rstrip())
            cur, w = "", 0
        cur, w = cur + t, w + tw
    if cur.strip():
        lines.append(cur.rstrip())
    return lines


def esc_html(s):
    return html.escape(s, quote=True)


def esc_str(s):
    return s.replace("\\", "\\\\").replace('"', '\\"')


def dot_source(states, start, rules, lang, gloss=None, zh=None):
    font = "PingFang SC" if lang == "zh" else "Helvetica"
    out = ["digraph G {",
           f'graph [rankdir=LR, nodesep=0.28, ranksep=0.4, pad=0.08, bgcolor="transparent", fontname="{font}"];',
           f'node [shape=box, style="rounded,filled", fillcolor="#ffffff", color="#8a8a8a", fontname="{font}", '
           'fontsize=12, margin="0.10,0.05", penwidth=1.4];',
           f'edge [fontname="{font}", fontsize=10.5, color="#7a7a7a", fontcolor="#555555", arrowsize=0.7, penwidth=1.2];',
           'start [shape=point, width=0.12, label="", id="gv-start", class="startdot"];',
           f'start -> n{start} [id="gv-startedge", class="startedge", arrowsize=0.6];']
    for i, s in enumerate(states):
        lab = "<B>" + "<BR/>".join(esc_html(x) for x in wrap(s, 20)) + "</B>"
        if gloss and gloss[i]:
            lab += '<BR/><FONT POINT-SIZE="10.5">' + "<BR/>".join(esc_html(x) for x in wrap(gloss[i], 20)) + "</FONT>"
        out.append(f'n{i} [id="gvn-{i}", class="st c{i % PALETTE}", label=<{lab}>];')
    for k, r in enumerate(rules):
        if lang == "zh":
            ev = re.sub(r"^(如果|若|假如|一旦)\s*", "", zh[k][1])
            lab = "\\n".join(esc_str(x) for x in wrap(ev, 20))
        else:
            lab = "\\n".join(esc_str(x) for x in wrap(re.sub(r"^if\s+", "", r["ev"]), 26))
        out.append(f'n{r["s"]} -> n{r["d"]} [id="gve-{k}", class="tr", label="{lab}"];')
    out.append("}")
    return "\n".join(out)


def _round(m):
    return m.group(1) + re.sub(r"-?\d+\.\d+", lambda x: f"{float(x.group(0)):.1f}".rstrip("0").rstrip("."), m.group(2)) + '"'


def svg_of(dot):
    """Graphviz SVG, trimmed for the page: no XML header, comments, titles, fixed size or background."""
    s = subprocess.run(["dot", "-Tsvg"], input=dot.encode(), capture_output=True, check=True).stdout.decode()
    s = s[s.index("<svg"):]
    s = re.sub(r"<!--.*?-->\n?", "", s, flags=re.S)
    s = re.sub(r"<title>.*?</title>\n?", "", s, flags=re.S)
    s = re.sub(r'<svg width="[^"]*" height="[^"]*"', "<svg", s, count=1)
    s = re.sub(r'<polygon fill="(?:white|transparent|none)" stroke="none" points="[^"]*"/>\n?', "", s, count=1)
    s = re.sub(r'( (?:d|points|x|y|transform|viewBox)=")([^"]*)"', _round, s)
    return s.strip()


def gloss_key(names):
    return hashlib.sha256(json.dumps([T.MODEL, GLOSS_DOMAIN, names], ensure_ascii=False).encode()).hexdigest()[:32]


def load_glosses():
    out = {}
    if GLOSS_CACHE.exists():
        for line in open(GLOSS_CACHE, encoding="utf-8"):
            try:
                x = json.loads(line)
            except json.JSONDecodeError:
                continue
            out[x["k"]] = x
    return out


def clean_gloss(name, z):
    z = z.strip().strip("“”\"'「」『』").strip()
    # no gloss when the translation only repeats the name, or has no Chinese in it
    return "" if not CJK.search(z) or z.lower() == name.lower() else z


def translate_names(env, names):
    """Glosses for one rule set's state names: one numbered list per request, checked line by line; one name per
    request if the list does not come back whole."""
    usage = Counter()
    src = "\n".join(f"{i}. {n}" for i, n in enumerate(names, 1))
    for _ in range(3):
        zh, use = T.call(env, src, "", domain=GLOSS_DOMAIN)
        usage.update({k: v for k, v in use.items() if isinstance(v, int)})
        got = {}
        for line in zh.split("\n"):
            m = re.match(r"^\s*(\d+)\s*[.、．)）]\s*(.+?)\s*$", line)
            if m:
                got.setdefault(int(m.group(1)), m.group(2))
        if sorted(got) == list(range(1, len(names) + 1)):
            return [clean_gloss(n, got[i]) for i, n in enumerate(names, 1)], "list", dict(usage)
    out = []
    for n in names:
        zh, use = T.call(env, "1. " + n, "", domain=GLOSS_DOMAIN)
        usage.update({k: v for k, v in use.items() if isinstance(v, int)})
        out.append(clean_gloss(n, re.sub(r"^\s*1\s*[.、．)）]\s*", "", zh)))
    return out, "one by one", dict(usage)


LOCK = threading.Lock()


def fetch_glosses(name_sets, workers=8):
    """Translate the state names of every rule set that has no gloss yet (rate limit: wait part of a minute on 429)."""
    have = load_glosses()
    todo = [ns for ns in name_sets if gloss_key(ns) not in have]
    print(f"state-name glosses: {len(name_sets)} rule sets, {len(todo)} to translate", flush=True)
    if not todo:
        return
    env = T.env_vars()

    def one(ns):
        errors = 0
        for _ in range(100):
            try:
                zh, how, usage = translate_names(env, ns)
                with LOCK, open(GLOSS_CACHE, "a", encoding="utf-8") as f:
                    f.write(json.dumps({"k": gloss_key(ns), "model": T.MODEL, "names": ns, "zh": zh, "how": how,
                                        "usage": usage}, ensure_ascii=False) + "\n")
                return how
            except urllib.error.HTTPError as e:
                if e.code == 429:
                    time.sleep(5 + 25 * random.random())
                    continue
                if e.code not in T.RETRY:
                    return f"http_{e.code}"
                errors += 1
            except Exception:  # noqa: BLE001
                errors += 1
            if errors >= 7:
                return "gave_up"
            time.sleep(min(60, 2 ** errors) + random.random())
        return "gave_up"

    with cf.ThreadPoolExecutor(workers) as ex:
        print("  results:", dict(Counter(ex.map(one, todo))), flush=True)


def build(rows, cache, render=True):
    """Diagrams per distinct user message, and per row its diagram id, flawed rules and the state they lead to.
    A diagram is {states, start, gloss, rules: [{s, d, en, zh}], svg_en, svg_zh}; svg_zh only when every Chinese rule
    line was matched. Needs Graphviz (dot) on the PATH when render is true."""
    glosses = load_glosses()
    diagrams, per_row = {}, []
    for r in rows:
        msg = r["user_message"]
        did = hashlib.sha256(msg.encode()).hexdigest()[:10]
        states, start, rules = parse_rules(msg)
        if did not in diagrams:
            zh = zh_events(r, cache, states, rules) if cache else None
            g = (glosses.get(gloss_key(states)) or {}).get("zh")
            gl = g if g and len(g) == len(states) else None
            dg = {"states": states, "start": start, "gloss": gl,
                  "rules": [{"s": x["s"], "d": x["d"], "en": x["en"], "zh": zh[k][0] if zh else None} for k, x in enumerate(rules)]}
            if render:
                dg["svg_en"] = svg_of(dot_source(states, start, rules, "en"))
                if zh:
                    dg["svg_zh"] = svg_of(dot_source(states, start, rules, "zh", gl, zh))
            diagrams[did] = dg
        flaw, bad = flaw_of(T.split_facts(r["flaw_facts"])[0], states, rules)
        per_row.append({"dg": did, "flaw": flaw, "bad": bad})
    return diagrams, per_row


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sheet", default=str(T.ANN / "human-sheet.csv"))
    ap.add_argument("--png", help="also write one PNG per diagram into this folder, for a look")
    a = ap.parse_args()
    rows = read_sheet(a.sheet)
    sets = []
    for r in rows:
        st = T.states_of(r["user_message"])
        if st not in sets:
            sets.append(st)
    fetch_glosses(sets)
    diagrams, per_row = build(rows, T.load_cache())
    size = sum(len(g.get("svg_en", "")) + len(g.get("svg_zh", "")) for g in diagrams.values())
    print(f"{len(diagrams)} diagrams for {len(rows)} rows; with Chinese text {sum('svg_zh' in g for g in diagrams.values())}; "
          f"with glosses {sum(bool(g['gloss']) for g in diagrams.values())}; SVG {size / 1e6:.2f} MB; "
          f"rows with flawed rules {sum(bool(x['flaw']) for x in per_row)}, flawed rules per row {dict(Counter(len(x['flaw']) for x in per_row))}")
    if a.png:
        out = Path(a.png)
        out.mkdir(parents=True, exist_ok=True)
        for did, g in diagrams.items():
            for lang in ("en", "zh"):
                if "svg_" + lang in g:
                    (out / f"{did}-{lang}.svg").write_text(g["svg_" + lang], encoding="utf-8")


if __name__ == "__main__":
    main()
