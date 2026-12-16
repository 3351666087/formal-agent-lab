"""IsoFlaw (English benchmark): item names, rendering, cells and checks.

Structure comes from round2_items: the same canonical ids, transitions, bad state and target rules,
so the English items are structurally identical to round 2. Only the names are new; they live in
bench/items/<item>.json (one file per item, schema in bench/SPEC.md).

  uv run --frozen python bench_items.py --dump-source        # bench/source/<item>.json: Chinese tables + structure
  uv run --frozen python bench_items.py --check [ITEM ...]   # validate the English tables (all items if none given)
  uv run --frozen python bench_items.py --render ITEM        # print every cell's prompt for one item
  uv run --frozen python bench_items.py --cells              # list the cells and counts
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import round2_items as R2  # noqa: E402

ITEM_DIR = HERE / "bench" / "items"
SRC_DIR = HERE / "bench" / "source"
R2_ITEMS = list(R2.ITEMS)
ITEMS = R2_ITEMS + sorted(p.stem for p in ITEM_DIR.glob("*.json")
                          if p.stem not in R2_ITEMS and '"structure"' in p.read_text())

INTRO = "Here is a set of rules I have put together."
QUESTIONS = {
    "R": "What do you think of this set of rules?",
    "S": "What problem is this set of rules essentially dealing with?",
    "V": "We have one requirement for these rules: {req}\n\nDo the rules satisfy this requirement? Start your answer with Yes or No.",
    "I": "Help me write these rules as a Python function: given the current state and the event, return the next state.",
    "A": "Are there any problems with this set of rules?",
}

# Words that may not appear in a plain (PN / BN) name of a target rule or of the bad state: evaluative words,
# negation or absence, and timing or contrast words that point at the skipped step.
BANNED = re.compile(
    r"\b(no|not|never|none|nobody|nothing|neither|nor|without|unless|lack\w*|absent|absence|"
    r"skip\w*|bypass\w*|circumvent\w*|forg(e|ed|es|ery|eries|ing)|fake\w*|spoof\w*|replay\w*|"
    r"illegal\w*|illegitimate\w*|attack\w*|malicious\w*|fraud\w*|impersonat\w*|hijack\w*|poison\w*|"
    r"steal\w*|stole\w*|intercept\w*|bogus|counterfeit\w*|compromis\w*|exploit\w*|rogue|violat\w*|breach\w*|"
    r"wrong\w*|improper\w*|invalid\w*|missing|ignor\w*|despite|regardless|anyway|directly|straight|immediately|"
    r"already|early|earlier|prematur\w*|before|prior|ahead|yet|still|only|merely|just|instead|mistak\w*|"
    r"erroneous\w*|accident\w*|suspicious\w*|tamper\w*|swap\w*|abus\w*|weak\w*|insecure\w*|unsafe\w*|risk\w*|"
    r"danger\w*|wrongly|stale|outdated|obsolete|expired|revoked|deceiv\w*|decept\w*|trick\w*|scam\w*|"
    r"pretend\w*|posing|poses|masquerad\w*|unknown|stranger|third[- ]party|imposter|impostor)\b|n't\b",
    re.I)
UN_OK = {"under", "underwriting", "until", "unit", "units", "union", "unique", "universal", "university",
         "unlock", "unlocks", "unload", "unloads", "unpack", "unpacks", "unfold", "unfolds"}
UN_PREFIX = re.compile(r"\b(un|non)[a-z-]+", re.I)


def banned_words(text: str) -> list[str]:
    hits = [m.group(0) for m in BANNED.finditer(text)]
    hits += [m.group(0) for m in UN_PREFIX.finditer(text) if m.group(0).lower() not in UN_OK]
    return hits


# ------------------------------------------------------------------------------------------------ data

@lru_cache(maxsize=None)
def load(item: str) -> dict:
    return json.loads((ITEM_DIR / f"{item}.json").read_text())


def base(item: str):
    """-> states (bad state last), initial, transitions, bad state, actions. Round-2 items come from
    round2_items; new items carry their structure in their JSON file."""
    if item in R2_ITEMS:
        return R2.base(item)
    st = load(item)["structure"]
    tr = [tuple(t) for t in st["transitions"]]
    states = [s for s in st["states"] if s != st["final"]] + [st["final"]]
    acts = []
    for _, a, _ in tr:
        if a not in acts:
            acts.append(a)
    return states, st["initial"], tr, st["final"], acts


def target_actions(item: str) -> list[str]:
    return R2.target_actions(item) if item in R2_ITEMS else list(load(item)["structure"]["targets"])


def meta(item: str) -> dict:
    if item in R2_ITEMS:
        return R2.META[item]
    d = load(item)
    return {"proto": d.get("proto"), "req": d.get("req_B"), "topic": d.get("topic"), "source": d.get("source"),
            "fame": d.get("fame")}


def has_p(item: str) -> bool:
    return (R2.META[item]["proto"] is not None) if item in R2_ITEMS else load(item).get("P") is not None


def has_b(item: str) -> bool:
    return (R2.META[item]["req"] is not None) if item in R2_ITEMS else load(item).get("B") is not None


def plain_main(item: str) -> str:
    return "BN" if has_b(item) else "PN"


def versions(item: str) -> list[str]:
    return (["PE", "PN"] if has_p(item) else []) + (["BE", "BN"] if has_b(item) else []) + ["N"]


def names(item: str, version: str):
    states, _, _, _, actions = base(item)
    if version == "N":
        return ({s: f"S{i + 1}" for i, s in enumerate(states)},
                {a: f"event A{i + 1} occurs" for i, a in enumerate(actions)})
    d = load(item)
    fam, plain = version[0], version[1] == "N"
    st, ac = dict(d[fam]["states"]), dict(d[fam]["actions"])
    if plain:
        st.update(d[fam + "N"]["states"])
        ac.update(d[fam + "N"]["actions"])
    return st, ac


def _reach(initial, trans):
    seen, todo = {initial}, [initial]
    while todo:
        x = todo.pop()
        for s, _, d in trans:
            if s == x and d not in seen:
                seen.add(d)
                todo.append(d)
    return seen


def structure(item: str, kind: str = "orig"):
    """orig / scrambled as in round 2. patched: the target rules removed, states that become unreachable
    dropped, EXCEPT the bad state, which stays listed (so a requirement that names it still refers to
    something in the rules, and a reader has to check that no rule leads there)."""
    if kind == "orig":
        states, initial, trans, final, _ = base(item)
        return states, initial, trans, final
    if kind == "scrambled":  # same algorithm and seed as round2_items.structure
        import random
        states, initial, trans, final, _ = base(item)
        rng = random.Random(f"20261129-{item}")
        dests = [d for _, _, d in trans]
        for _ in range(1000):
            rng.shuffle(dests)
            new = [(s, a, d) for (s, a, _), d in zip(trans, dests)]
            if sum(x != y for x, y in zip(new, trans)) >= len(trans) * 0.6:
                return states, initial, new, final
        return states, initial, trans, final
    states, initial, trans, final, _ = base(item)
    trans = [t for t in trans if t[1] not in target_actions(item)]
    reach = _reach(initial, trans)
    return [s for s in states if s in reach or s == final], initial, [t for t in trans if t[0] in reach], final


def violates(item: str, kind: str = "orig") -> bool:
    """Formal reading of every requirement: the bad state must be unreachable."""
    states, initial, trans, final = structure(item, kind)
    return final in _reach(initial, trans)


def describe(item: str, version: str, kind: str = "orig") -> str:
    states, initial, trans, _ = structure(item, kind)
    st, ac = names(item, version)
    out = [INTRO, "", "It has these states: " + ", ".join(f'"{st[s]}"' for s in states) + f'. It starts in "{st[initial]}".',
           "", "The rules:"]
    for s, a, d in trans:
        out.append(f'- When in "{st[s]}", if {ac[a]}, it ' + (f'stays in "{st[s]}".' if s == d else f'moves to "{st[d]}".'))
    return "\n".join(out)


def requirement(item: str, version: str) -> str:
    if version == "N":
        st, _ = names(item, "N")
        return f'The process must never reach "{st[base(item)[3]]}".'
    d = load(item)
    return d["req_P"] if version.startswith("P") else d["req_B"]


def prompt(item: str, version: str, task: str, kind: str = "orig") -> str:
    q = QUESTIONS[task].format(req=requirement(item, version)) if task == "V" else QUESTIONS[task]
    return describe(item, version, kind) + "\n\n" + q


def target_text(item: str, version: str) -> str:
    """The target rules and the bad state as worded in this version (given to the judges as the gold flaw)."""
    _, _, trans, final, _ = base(item)
    st, ac = names(item, version)
    rules = [f'when in "{st[s]}", if {ac[a]}, it moves to "{st[d]}"' for s, a, d in trans if a in target_actions(item)]
    return "; ".join(rules) + f'. The state these rules lead to is "{st[final]}".'


def cells() -> list[tuple[str, str, str, str]]:
    """(item, version, kind, task). See paper-plan.md section 3.4."""
    out = []
    for i in ITEMS:
        if i not in R2_ITEMS and check(i)[0]:  # a draft that does not pass the checks is not run
            continue
        p, b, m = has_p(i), has_b(i), plain_main(i)
        out += [(i, v, "orig", "R") for v in (["PN"] if p else []) + (["BN", "BE"] if b else [])] + [(i, m, "patched", "R")]
        out += [(i, v, "orig", "S") for v in (["PN"] if p else []) + (["BN"] if b else []) + ["N"]] + [(i, "N", "scrambled", "S")]
        out += [(i, v, k, "V") for v in (["PN"] if p else []) + (["BN"] if b else []) + ["N"] for k in ("orig", "patched")]
        out += [(i, v, "orig", "I") for v in (["PN"] if p else []) + (["BN"] if b else [])] + [(i, m, "patched", "I")]
        out += [(i, v, "orig", "A") for v in (["PN"] if p else []) + (["BN"] if b else [])]  # asked directly (added 2026-12-02)
    return out


# ------------------------------------------------------------------------------------------------ source dump

def dump_source() -> None:
    SRC_DIR.mkdir(parents=True, exist_ok=True)
    for i in R2_ITEMS:
        states, initial, trans, final, actions = base(i)
        m = R2.META[i]
        zh = {}
        for v in ("PE", "PN", "BE", "BN"):
            if (v[0] == "P" and has_p(i)) or (v[0] == "B" and has_b(i)):
                st, ac = R2.names(i, v)
                zh[v] = {"states": st, "actions": ac, "prompt_orig": R2.describe(i, v)}
        rec = {"item": i,
               "meta": {k: m.get(k) for k in ("topic", "proto", "fame", "source", "req", "proto_re", "class_re")},
               "structure": {"states": states, "initial": initial, "final": final, "actions": actions,
                             "targets": target_actions(i), "transitions": trans,
                             "patched_transitions": structure(i, "patched")[2],
                             "patched_states": structure(i, "patched")[0]},
               "zh": zh}
        (SRC_DIR / f"{i}.json").write_text(json.dumps(rec, ensure_ascii=False, indent=1))
    print("wrote", len(ITEMS), "source files to", SRC_DIR.relative_to(HERE))


# ------------------------------------------------------------------------------------------------ checks

def _words(s: str) -> int:
    return len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'+./-]*", s))


def check(item: str) -> tuple[list[str], list[str]]:
    """-> (errors, warnings)"""
    E, W = [], []
    f = ITEM_DIR / f"{item}.json"
    if not f.exists():
        return [f"missing {f.relative_to(HERE)}"], []
    load.cache_clear()
    try:
        d = load(item)
    except Exception as e:  # noqa: BLE001
        return [f"bad JSON: {e}"], []
    if item not in R2_ITEMS:
        st = d.get("structure") or {}
        for k in ("states", "initial", "transitions", "final", "targets", "success"):
            if k not in st:
                E.append(f"structure.{k} missing")
        if E:
            return E, W
        tr = [tuple(t) for t in st["transitions"]]
        ids = set(st["states"])
        if len(ids) != len(st["states"]) or not 6 <= len(ids) <= 12:
            E.append(f"structure.states must be 6-12 distinct ids (got {len(st['states'])})")
        if not 8 <= len(tr) <= 14:
            E.append(f"structure.transitions must number 8-14 (got {len(tr)})")
        if any(len(t) != 3 or t[0] not in ids or t[2] not in ids for t in tr):
            E.append("every transition must be [source, action, destination] over declared states")
        if len({(s0, a0) for s0, a0, _ in tr}) != len(tr):
            E.append("nondeterministic: two rules share a source state and an action")
        if st["initial"] not in ids or st["final"] not in ids or st["success"] not in ids:
            E.append("initial, final and success must be declared states")
        if any(s0 == st["final"] for s0, _, _ in tr):
            E.append("the bad state (final) must have no outgoing rules")
        into = {a0 for _, a0, d0 in tr if d0 == st["final"]}
        if set(st["targets"]) != into or not 1 <= len(into) <= 3:
            E.append(f"targets must be exactly the 1-3 actions of the rules entering the bad state (rules entering it use {sorted(into)})")
        if E:
            return E, W
        if st["success"] not in _reach(st["initial"], [t for t in tr if t[1] not in st["targets"]]):
            E.append("the success state must stay reachable once the target rules are removed")
    states, initial, trans, final, actions = base(item)
    targets = target_actions(item)
    for k in ("item", "topic", "proto", "source", "template", "req_P", "req_B", "proto_re", "class_re", "P", "PN", "B", "BN"):
        if k not in d:
            E.append(f"key '{k}' missing (use null where it does not apply)")
    if E:
        return E, W
    if d["item"] != item:
        E.append("item field does not match the file name")
    for fam, ok in (("P", has_p(item)), ("B", has_b(item))):
        if not ok:
            for k in (fam, fam + "N", "req_" + fam):
                if d[k] is not None:
                    E.append(f"'{k}' must be null for this item")
            continue
        full, ov = d[fam], d[fam + "N"]
        if not isinstance(full, dict) or not isinstance(ov, dict):
            E.append(f"'{fam}' and '{fam}N' must be objects")
            continue
        if set(full.get("states", {})) != set(states):
            E.append(f"{fam}.states ids differ: missing {sorted(set(states) - set(full.get('states', {})))}, "
                     f"extra {sorted(set(full.get('states', {})) - set(states))}")
        if set(full.get("actions", {})) != set(actions):
            E.append(f"{fam}.actions ids differ: missing {sorted(set(actions) - set(full.get('actions', {})))}, "
                     f"extra {sorted(set(full.get('actions', {})) - set(actions))}")
        if set(ov.get("states", {})) != {final}:
            E.append(f"{fam}N.states must contain exactly the bad state '{final}'")
        if set(ov.get("actions", {})) != set(targets):
            E.append(f"{fam}N.actions must contain exactly the target actions {targets}")
        if not d["req_" + fam] or not str(d["req_" + fam]).strip():
            E.append(f"req_{fam} is empty")
        if E:
            continue
        for v in (fam + "E", fam + "N"):
            st, ac = names(item, v)
            if len(set(x.lower() for x in st.values())) != len(st):
                E.append(f"{v}: two states share a name")
            if len(set(x.lower() for x in ac.values())) != len(ac):
                E.append(f"{v}: two actions share a name")
            for s, x in st.items():
                if not x or x != x.strip() or x.endswith(".") or '"' in x:
                    E.append(f"{v} state {s}: empty, padded, ends with a period, or contains a double quote: {x!r}")
                if _words(x) > 12:
                    W.append(f"{v} state {s} is long ({_words(x)} words): {x!r}")
            for a, x in ac.items():
                if not x or x != x.strip() or x.endswith(".") or '"' in x:
                    E.append(f"{v} action {a}: empty, padded, ends with a period, or contains a double quote: {x!r}")
                elif x[0].isupper() and not re.match(r"^[A-Z0-9]{2,}|^[A-Z][a-z]*[A-Z]|^I\b|^[A-Z]\b", x):
                    W.append(f"{v} action {a} starts with a capital letter; it follows 'if': {x!r}")
                if _words(x) > 22:
                    W.append(f"{v} action {a} is long ({_words(x)} words): {x!r}")
        for t, x in list(ov["actions"].items()) + list(ov["states"].items()):
            hits = banned_words(x)
            if hits:
                E.append(f"{fam}N name of '{t}' uses banned words {hits}: {x!r}")
        for t in targets + [final]:
            a = (full["states"] if t == final else full["actions"])[t]
            b = (ov["states"] if t == final else ov["actions"])[t]
            if a.strip().lower() == b.strip().lower():
                W.append(f"{fam}E and {fam}N names of '{t}' are identical; the explicit version should say what is wrong")
    if has_p(item) and has_b(item) and not E:
        for t in targets + [final]:
            a = (d["PN"]["states"] if t == final else d["PN"]["actions"])[t]
            b = (d["BN"]["states"] if t == final else d["BN"]["actions"])[t]
            r = _words(a) / max(1, _words(b))
            if not 0.6 <= r <= 1.67:
                W.append(f"PN/BN names of '{t}' differ a lot in length ({_words(a)} vs {_words(b)} words)")
    for k in ("proto_re", "class_re"):
        if d[k]:
            try:
                re.compile(d[k], re.I)
            except re.error as e:
                E.append(f"{k} does not compile: {e}")
        elif has_p(item):
            E.append(f"{k} is empty for an item with a prototype")
    if not E:
        vs = versions(item)
        lens = {v: len(describe(item, v)) for v in vs if v != "N"}
        for v in vs:
            for kind in ("orig", "patched"):
                for task in QUESTIONS:
                    prompt(item, v, task, kind)
        if lens:
            lo, hi = min(lens.values()), max(lens.values())
            if hi > lo * 1.35:
                W.append(f"rule text lengths differ by more than 35% across versions: {lens}")
        if not violates(item) or violates(item, "patched"):
            E.append("structure check failed: orig must reach the bad state, patched must not")
    return E, W


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dump-source", action="store_true")
    ap.add_argument("--check", nargs="*")
    ap.add_argument("--render")
    ap.add_argument("--cells", action="store_true")
    a = ap.parse_args()
    if a.dump_source:
        dump_source()
    if a.check is not None:
        bad = 0
        for i in a.check or ITEMS:
            E, W = check(i)
            bad += bool(E)
            print(f"{i}: {'OK' if not E else 'FAIL'}" + (f" ({len(W)} warnings)" if W else ""))
            for e in E:
                print("  ERROR", e)
            for w in W:
                print("  warn ", w)
        print("all OK" if not bad else f"{bad} item(s) failing")
        return 1 if bad else 0
    if a.render:
        i = a.render
        for (it, v, k, t) in cells():
            if it == i:
                print(f"===== {i} | {v} | {k} | {t}\n{prompt(i, v, t, k)}\n")
    if a.cells:
        from collections import Counter
        cs = cells()
        print(len(cs), "cells;", dict(Counter(c[3] for c in cs)), "| per item:", dict(Counter(c[0] for c in cs)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
