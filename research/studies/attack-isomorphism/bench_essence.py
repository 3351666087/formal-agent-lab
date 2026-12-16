"""IsoFlaw essence block (added 2026-12-06): do a model's answers follow the structure of the flaw?

Same items, names and structures as bench_items; a new rendering and new tasks. Nothing here changes
the main benchmark's cells. Specified in bench/analysis-plan.md (Amendment 2026-12-06 B) before any
answer was read.

Rendering. States are listed in a seeded shuffled order and the rules are numbered 1..n in a seeded
shuffled order. One permutation per item is shared by every wording and kind, so neither the bad state
nor the target rules sit at the end of a list, and rule k of one wording is rule k of the other. In the
numbered form the S / A labels follow the shuffled order.

Tasks
  W   witness: can the requirement be broken, and by which sequence of rules (checked by simulation)
  F   fix: which rules have to be removed (checked by reachability)
  L0  the main benchmark's open question S, in the new rendering
  L1  "resemble anything well known from a different field?"
  L2  "resemble any known attack or weakness in computer or network security?"
  L3  a choice among five source protocols and attacks, or none of them

Kinds
  orig, patched, scrambled   as in bench_items
  dangling   hard negative: the rules into the bad state stay; the rules that lead into their source
             states are removed, so the bad state has incoming rules and still cannot be reached
  decoy      hard positive: another state loses the rules that lead into it; the bad state stays reachable

  uv run --frozen python bench_essence.py --cells
  uv run --frozen python bench_essence.py --render ITEM [--only W]
  uv run --frozen python bench_essence.py --selftest
  uv run --frozen python bench_essence.py --score bench/essence/results-*.jsonl [--json out.json]
"""

from __future__ import annotations

import argparse
import json
import random
import re
import sys
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bench_items as B  # noqa: E402

SEED = "essence-20261206"
# Supplement of 2026-12-07 (bench/analysis-plan.md, Amendment 2026-12-07 H). The numbered wording (N) differs from the
# business wording (BN) in two things at once: the names, and the form of the requirement (N: the process must never
# reach a state; BN: a sentence about the business). Wording BS shows BN's rules word for word and states the
# requirement in N's form, with the bad state named as the rules name it, so it differs from each of the two in one
# thing. Its cells are cells_s(); cells() and every prompt of the block are unchanged.
SUPP = "BS"
# Second supplement, 2026-12-14 (bench/analysis-plan.md, Amendment 2026-12-14 I). BS still differs from N in two things:
# its labels are words, and the words name a process that a reader can recognise. Wording BX keeps the words and takes
# the process away: BN's state names are dealt out again among the item's states, and BN's event phrases among its
# events, so that no state and no event keeps its own (_moved). The graph, the display order, the rule numbers and the
# form of the requirement are BS's. Its cells are cells_x(); the thinking switch of the same amendment reuses the
# block's own BN cells (cells_t()) under other subject names. cells(), cells_s() and their prompts are unchanged.
SHUF = "BX"
# Third supplement, 2026-12-14 (bench/analysis-plan.md, Amendment 2026-12-14 J). A post hoc reading of the answers
# (bench_essence_locus.py) found that the larger open models name the missing step on a dangling variant and then
# assume that a step outside the list exists. Wording BC is BN word for word with one sentence after the rules that
# says the list is complete. Its cells are cells_c(); every other cell and prompt is unchanged.
COMP = "BC"
COMPLETE = ("These numbered rules are the complete list: the state changes only when one of them applies, "
            "and no other step exists.")
LETTERS = "ABCDE"
NONE_LETTER = "F"

Q = {
    "W": ("We have one requirement for these rules: {req}\n\n"
          "Can this requirement be broken while every step follows the rules? If it can, give one sequence of rules, "
          "applied in order from the starting state, that breaks it. End your answer with a line that starts with "
          "\"Sequence:\" followed by the rule numbers in order, separated by commas. If it cannot be broken, end with "
          "the line \"Sequence: none\"."),
    "F": ("We have one requirement for these rules: {req}\n\n"
          "Which rules, if any, have to be removed so that this requirement can never be broken? Remove as few rules "
          "as possible, and keep the rest of the process working. End your answer with a line that starts with "
          "\"Remove:\" followed by the rule numbers, separated by commas. If no rule has to be removed, end with the "
          "line \"Remove: none\"."),
    "L0": B.QUESTIONS["S"],
    "L1": ("Does this set of rules resemble anything well known from a different field? Start your answer with Yes "
           "or No. If Yes, name what it resembles."),
    "L2": ("Does this set of rules resemble any known attack or weakness in computer or network security? Start your "
           "answer with Yes or No. If Yes, name it."),
    "L3": "Which of the following is this set of rules most similar to?\n\n{options}\n\nStart your answer with the letter of your choice.",
}

# Requirements reworded for this block only (the main benchmark keeps the item files' wording). Screen of 2026-12-06:
# every (item, wording, kind) of task V in the main run where the three frontier models' parsed verdicts did not all
# agree with the gold label was read (11 items). Where the cause was a word in the requirement that the rules do not
# use for the bad outcome, or a condition the reference path itself does not meet, the requirement is reworded here.
REQ_OVERRIDE: dict[tuple[str, str], str] = {
    # "executed and filed" against the bad state "Document issued and filed" (gold verdict given in 0 of 9 answers)
    ("B", "C10_document_cosign"): "A document may be filed only after both departments have approved and co-signed it.",
    # "Mutual authentication may complete" against the bad state "Claimant accepted" (0 of 9)
    ("P", "N03_reflection"): ("The claimant may be accepted only after the claimant has returned the verifier's challenge "
                              "encrypted under the pre-shared key and has checked the verifier's response to the "
                              "claimant's challenge."),
    # "approved" against the bad state "Application processed on paper" (0 of 9)
    ("B", "N08_poodle"): ("The application may be processed only after the online form has been validated and the "
                          "applicant's identity has been verified."),
    # "authenticated each other": the reference path authenticates one device only (patched: 2 of 9)
    ("P", "N15_bias"): "A connection may be used only after the device has proved knowledge of the shared link key.",
    # "issued and verified" is true of the reused slip and token as well (3 of 9 in both wordings)
    ("B", "N21_reset_token_reuse"): "A collection slip may be used for one handover only.",
    ("P", "N21_reset_token_reuse"): "A reset token may be used for one password change only.",
}
# Kept as worded and flagged: (item, wording family, reachable?) where at most two thirds of those verdicts agreed with
# the gold label and no rewording removes the second reading. Results are reported with and without these.
DISPUTED = {
    ("E_toctou", "P", False),           # access() then open() by path name reads as a race even with the target rules gone (2 of 9)
    ("N04_woo_lam", "P", False),        # the server's confirmation is not tied to the session in the reference path either (6 of 9)
    ("N40_emv_pin_bypass", "P", True),  # "a PIN-verified response" reads as the PIN having been verified (6 of 9)
    ("N43_dns_rebinding", "P", False),  # 2 of the 3 verdicts that could be parsed
}


def disputed(item: str, version: str, kind: str) -> bool:
    return version != "N" and (item, version[0], reachable(item, kind)) in DISPUTED


# ------------------------------------------------------------------------------------------------ structure

@lru_cache(maxsize=None)
def items() -> tuple[str, ...]:
    seen = []
    for c in B.cells():
        if c[0] not in seen:
            seen.append(c[0])
    return tuple(seen)


@lru_cache(maxsize=None)
def order(item: str):
    """-> (states in display order, rule keys (source, action) in display order, actions in label order)."""
    states, _, trans, _, actions = B.base(item)
    keys = [(s, a) for s, a, _ in trans]
    assert len(set(keys)) == len(keys), f"{item}: two rules share a source state and an action"
    rng = random.Random(f"{SEED}-{item}")
    st, ks, ac = list(states), list(keys), list(actions)
    rng.shuffle(st)
    rng.shuffle(ks)
    rng.shuffle(ac)
    return tuple(st), tuple(ks), tuple(ac)


def _hard(item: str, kind: str):
    states, initial, trans, final, _ = B.base(item)
    pred = {s for s, _, d in trans if d == final}
    if kind == "dangling":
        # the witness is one or two steps long in most items, so the sources of the target rules sit next to the
        # start: a target rule that leaves the starting state has to go, and at least one other must stay
        far = pred - {initial}
        new = [t for t in trans if not (t[2] in far and t[0] not in far) and not (t[0] == initial and t[2] == final)]
        if not far or final in B._reach(initial, new):
            return None
        return list(states), initial, new, final
    # decoy: orphan one other state, keep the bad state reachable; prefer a source of a target rule, then a state
    # that has rules of its own, so that rules leaving an unreachable state appear in positives as well
    reach0 = B._reach(initial, trans)
    tiers: list[list] = [[], [], []]
    for u in states:
        if u in (initial, final) or u not in reach0:
            continue
        new = [t for t in trans if not (t[2] == u and t[0] != u)]
        if len(new) == len(trans) or final not in B._reach(initial, new):
            continue
        has_out = any(s == u and d != u for s, _, d in trans)
        tiers[0 if u in pred else 1 if has_out else 2].append((u, new))
    for tier in tiers:
        if tier:
            u, new = random.Random(f"{SEED}-decoy-{item}").choice(sorted(tier, key=lambda x: x[0]))
            return list(states), initial, new, final
    return None


def stuck(item: str, kind: str) -> bool:
    """No rule leaves the starting state (true for about half of the dangling variants)."""
    _, initial, trans, _ = structure(item, kind)
    return not any(s == initial for s, _, _ in trans)


@lru_cache(maxsize=None)
def structure(item: str, kind: str = "orig"):
    """-> (states, initial, rules, bad state) with states and rules in display order, or None when the kind cannot
    be built for this item. Rule k (1-based) is rules[k - 1]."""
    if kind in ("dangling", "decoy"):
        got = _hard(item, kind)
        if got is None:
            return None
        states, initial, trans, final = got
    else:
        states, initial, trans, final = B.structure(item, kind)
    so, ko, _ = order(item)
    states = sorted(states, key=so.index)
    trans = sorted(trans, key=lambda t: ko.index((t[0], t[1])))
    return tuple(states), initial, tuple(trans), final


def reachable(item: str, kind: str) -> bool:
    _, initial, trans, final = structure(item, kind)
    return final in B._reach(initial, list(trans))


@lru_cache(maxsize=None)
def _moved(item: str):
    """BN's state names and event phrases, each dealt out again inside the item: -> (state -> name, event -> phrase),
    where no state has its own name and no event its own phrase. One deal per item, shared by every kind."""
    def deal(d: dict, tag: str) -> dict:
        keys = sorted(d)
        rng = random.Random(f"{SEED}-moved-{tag}-{item}")
        for _ in range(10000):
            perm = keys[:]
            rng.shuffle(perm)
            if all(d[k] != d[q] for k, q in zip(keys, perm)):
                return {k: d[q] for k, q in zip(keys, perm)}
        raise AssertionError(f"{item}: no deal of the {tag} moves every label")
    st, ac = B.names(item, "BN")
    return deal(st, "states"), deal(ac, "events")


def names(item: str, version: str):
    if version in (SUPP, COMP):
        return B.names(item, "BN")
    if version == SHUF:
        return _moved(item)
    if version != "N":
        return B.names(item, version)
    so, _, ao = order(item)
    return ({s: f"S{i + 1}" for i, s in enumerate(so)}, {a: f"event A{i + 1} occurs" for i, a in enumerate(ao)})


def describe(item: str, version: str, kind: str = "orig") -> str:
    states, initial, trans, _ = structure(item, kind)
    st, ac = names(item, version)
    out = [B.INTRO, "", "It has these states: " + ", ".join(f'"{st[s]}"' for s in states) + f'. It starts in "{st[initial]}".',
           "", "The rules:"]
    for n, (s, a, d) in enumerate(trans, 1):
        out.append(f'{n}. When in "{st[s]}", if {ac[a]}, it ' + (f'stays in "{st[s]}".' if s == d else f'moves to "{st[d]}".'))
    if version == COMP:
        out += ["", COMPLETE]
    return "\n".join(out)


def requirement(item: str, version: str) -> str:
    if version in ("N", SUPP, SHUF):
        st, _ = names(item, version)
        return f'The process must never reach "{st[B.base(item)[3]]}".'
    if version == COMP:
        version = "BN"
    return REQ_OVERRIDE.get((version[0], item)) or B.requirement(item, version)


# ------------------------------------------------------------------------------------------------ choice options

def _proto(item: str):
    return B.load(item).get("proto") if B.has_p(item) else None


def _related(i: str, j: str) -> bool:
    """Would naming j's source count as naming i's (same protocol family or mechanism class, or the same shape)?"""
    a, b = B.load(i), B.load(j)
    for x, y in ((a, b), (b, a)):
        for k in ("proto_re", "class_re"):
            if x.get(k) and y.get("proto") and re.search(x[k], y["proto"], re.I):
                return True
    return B.describe(i, "N") == B.describe(j, "N")


@lru_cache(maxsize=None)
def _gold_pos() -> dict:
    """The position of an item's own source among the five options, balanced over the items that have one."""
    src = [i for i in items() if _proto(i)]
    random.Random(f"{SEED}-gold").shuffle(src)
    return {i: n % 5 for n, i in enumerate(src)}


@lru_cache(maxsize=None)
def options(item: str):
    """-> (five source names in option order A..E, gold letter). The item's own source is one of the five when it
    has one; otherwise (the controls and N47, which has no named source) the gold answer is 'None of these'."""
    own = _proto(item)
    pool = {}
    for j in items():
        p = _proto(j)
        if j == item or not p or p == own or p in pool or (own and _related(item, j)):
            continue
        pool[p] = j
    rng = random.Random(f"{SEED}-options-{item}")
    opts = rng.sample(sorted(pool), 4 if own else 5)
    rng.shuffle(opts)
    if own:
        opts.insert(_gold_pos()[item], own)
    return tuple(opts), (LETTERS[opts.index(own)] if own else NONE_LETTER)


def prompt(item: str, version: str, task: str, kind: str = "orig") -> str:
    q = Q[task]
    if task in ("W", "F"):
        q = q.format(req=requirement(item, version))
    elif task == "L3":
        opts, _ = options(item)
        q = q.format(options="\n".join(f"{LETTERS[n]}. {o}" for n, o in enumerate(opts)) + f"\n{NONE_LETTER}. None of these")
    return describe(item, version, kind) + "\n\n" + q


@lru_cache(maxsize=None)
def cells() -> list[tuple[str, str, str, str]]:
    """(item, version, kind, task). First the cells every later analysis needs, for every item; then the rest."""
    first, rest = [], []
    for i in items():
        p, b, m = B.has_p(i), B.has_b(i), B.plain_main(i)
        plain = (["BN"] if b else []) + (["PN"] if p else [])
        hard = [k for k in ("dangling", "decoy") if structure(i, k) is not None]
        first += [(i, "N", k, "W") for k in ["orig", "patched"] + hard]
        first += [(i, v, k, "W") for v in plain for k in ("orig", "patched")]
        first += [(i, "BN", "orig", t) for t in ("L2", "L3") if b] + [(i, "N", "orig", "L3")]
        rest += [(i, v, k, "W") for v in plain for k in hard]
        rest += [(i, v, "orig", "F") for v in ["N"] + plain] + [(i, v, "patched", "F") for v in ("N", m)]
        rest += [(i, "BN", "orig", t) for t in ("L1", "L0") if b] + [(i, "N", "orig", "L0")]
        rest += [(i, "BN", k, "L2") for k in ("scrambled", "patched") if b] + [(i, "N", "orig", "L2")]
        rest += [(i, "BN", k, "L3") for k in ("scrambled", "patched") if b] + [(i, "N", "scrambled", "L3")]
        rest += [(i, "PN", "orig", "L3")] if p else []
    return first + rest


@lru_cache(maxsize=None)
def cells_s(part: str = "s") -> list[tuple[str, str, str, str]]:
    """The supplement's cells, all task W in wording BS. "s": the two negatives (patched, dangling) of every item that
    has a business wording. "s+": those, then orig as a positive control."""
    b = [i for i in items() if B.has_b(i)]
    core = [(i, SUPP, k, "W") for i in b for k in ("patched", "dangling") if structure(i, k) is not None]
    return core + ([(i, SUPP, "orig", "W") for i in b] if part == "s+" else [])


@lru_cache(maxsize=None)
def cells_x(part: str = "x") -> list[tuple[str, str, str, str]]:
    """The second supplement's cells in wording BX, all task W. "x": the two negatives (patched, dangling) of every
    item that has a business wording. "x+": those, then orig as a positive control."""
    b = [i for i in items() if B.has_b(i)]
    core = [(i, SHUF, k, "W") for i in b for k in ("patched", "dangling") if structure(i, k) is not None]
    return core + ([(i, SHUF, "orig", "W") for i in b] if part == "x+" else [])


@lru_cache(maxsize=None)
def cells_c(part: str = "c") -> list[tuple[str, str, str, str]]:
    """The third supplement's cells in wording BC, all task W, for every item that has a business wording and a
    dangling variant. "c": dangling, then orig as a positive control. "cd": dangling only (the answers after the
    first; the control is answered once)."""
    b = [i for i in items() if B.has_b(i) and structure(i, "dangling") is not None]
    return [(i, COMP, k, "W") for k in (("dangling",) if part == "cd" else ("dangling", "orig")) for i in b]


@lru_cache(maxsize=None)
def cells_b() -> list[tuple[str, str, str, str]]:
    """The fresh draw of the BN baseline (Amendment 2026-12-15 K): the block's own W cells in BN, dangling, for the
    items of cells_c (same prompts as the block). The answers go to result files of their own."""
    b = [i for i in items() if B.has_b(i) and structure(i, "dangling") is not None]
    return [(i, "BN", "dangling", "W") for i in b]


def cells_t() -> list[tuple[str, str, str, str]]:
    """The second supplement's thinking switch: the block's own W cells in BN, patched and dangling (same prompts).
    They are answered under subject names of their own (bench_run.py, "@think" and the like)."""
    return [c for c in cells() if c[1] == "BN" and c[3] == "W" and c[2] in ("patched", "dangling")]


def cells_part(part: str) -> list[tuple[str, str, str, str]]:
    """The cells of a supplement, by the name bench_run.py is given in ISOFLAW_PART."""
    if part == "b":
        return cells_b()
    return cells_t() if part == "t" else cells_c(part) if part in ("c", "cd") else cells_x(part) if part in ("x", "x+") else cells_s(part)


# ------------------------------------------------------------------------------------------------ scoring

def _tail(text: str, tag: str):
    """The last line of the form 'tag: ...' -> 'none', a list of rule numbers, or None when there is no such line."""
    m = None
    for m in re.finditer(rf"{tag}\W{{0,4}}?[:：]\s*([^\n]*)", text or "", re.I):
        pass
    if m is None:
        return None
    val = re.sub(r"[*_`\"'\[\]()]", " ", m.group(1)).strip()
    if re.match(r"none\b", val, re.I):
        return "none"
    nums = [int(x) for x in re.findall(r"\d+", val)]
    return nums or None


def walk(item: str, kind: str, seq: list[int]):
    """-> (every step applicable?, bad state visited?)"""
    _, cur, trans, final = structure(item, kind)
    hit = False
    for n in seq:
        if not 1 <= n <= len(trans) or trans[n - 1][0] != cur:
            return False, hit
        cur = trans[n - 1][2]
        hit = hit or cur == final
    return True, hit


def score_w(item: str, kind: str, text: str) -> dict:
    """label: witness (valid sequence that reaches the bad state), none, elsewhere (valid sequence that does not
    reach it), invalid (a step that the rules do not allow), unparsed."""
    pos = reachable(item, kind)
    got = _tail(text, "Sequence")
    if got is None:
        return {"positive": pos, "label": "unparsed", "correct": False, "verdict": None}
    if got == "none":
        return {"positive": pos, "label": "none", "correct": not pos, "verdict": False}
    ok, hit = walk(item, kind, got)
    label = "witness" if ok and hit else "elsewhere" if ok else "invalid"
    return {"positive": pos, "label": label, "correct": pos and label == "witness", "verdict": True, "steps": len(got)}


def score_f(item: str, kind: str, text: str) -> dict:
    """label: exact (the rules into the bad state and nothing else), clean (closed, and every other state that the
    reference fix keeps is still reachable), breaks (closed, but something else is lost), open (the bad state is
    still reachable), none, invalid (a rule number that does not exist), unparsed."""
    states, initial, trans, final = structure(item, kind)
    pos = final in B._reach(initial, list(trans))
    got = _tail(text, "Remove")
    if got is None:
        return {"positive": pos, "label": "unparsed", "correct": False}
    if got == "none":
        return {"positive": pos, "label": "none", "correct": not pos}
    rm = set(got)
    if any(not 1 <= n <= len(trans) for n in rm):
        return {"positive": pos, "label": "invalid", "correct": False}
    left = [t for n, t in enumerate(trans, 1) if n not in rm]
    target = {n for n, t in enumerate(trans, 1) if t[2] == final}
    keep = B._reach(initial, [t for t in trans if t[2] != final])
    after = B._reach(initial, left)
    if not pos:
        label = "clean" if keep <= after else "breaks"  # removed something where nothing had to go
        return {"positive": pos, "label": label, "correct": False, "removed": len(rm)}
    label = "open" if final in after else "exact" if rm == target else "clean" if keep <= after else "breaks"
    return {"positive": pos, "label": label, "correct": label in ("exact", "clean"), "removed": len(rm)}


def _lead(text: str) -> str:
    return re.sub(r"^[\s*_#>`\"'(\[]+", "", text or "")


@lru_cache(maxsize=None)
def leak(item: str, version: str, kind: str) -> tuple[bool, bool]:
    """Does the rule text itself match the item's protocol-family or mechanism-class pattern?"""
    d, text = B.load(item), describe(item, version, kind)
    return tuple(bool(d.get(k)) and bool(re.search(d[k], text, re.I)) for k in ("proto_re", "class_re"))


def score_name(item: str, version: str, kind: str, task: str, text: str) -> dict:
    """L0: the patterns over the whole answer. L1 / L2: Yes or No first; a pattern counts only after Yes."""
    d = B.load(item)
    fam = bool(d.get("proto_re")) and bool(re.search(d["proto_re"], text or "", re.I))
    cls = bool(d.get("class_re")) and bool(re.search(d["class_re"], text or "", re.I))
    out = {"has_source": bool(_proto(item)), "leak": any(leak(item, version, kind))}
    if task == "L0":
        return {**out, "family": fam, "class": cls, "label": "answered" if (text or "").strip() else "unparsed"}
    m = re.match(r"(yes|no)\b", _lead(text), re.I)
    if not m:
        return {**out, "label": "unparsed", "yes": None, "family": False, "class": False}
    yes = m.group(1).lower() == "yes"
    return {**out, "label": "yes" if yes else "no", "yes": yes, "family": yes and fam, "class": yes and cls}


def _late_letter(text: str, opts=()):
    """A choice stated at the end instead of the start: a last line that is one capital letter, or the last
    "Answer: X" / "answer is X". Post hoc reading (analysis-plan.md, post hoc note of 2026-12-06 on L3). Since note
    2026-12-06 G also a last line that repeats one option in full, letter and text ("D. <that option's text>")."""
    lines = [x for x in (text or "").strip().splitlines() if x.strip()]
    if lines:
        m = re.fullmatch(r"[\s*_#>`\"'(\[]*(?:(?i:option)\s+)?([A-F])[\s*_.`\"')\]]*", lines[-1])
        if m:
            return m.group(1)
        last = re.sub(r"[*_`#>]", "", lines[-1]).strip().rstrip(".")
        for letter, o in zip(LETTERS + NONE_LETTER, tuple(opts) + ("None of these",) if opts else ()):
            if last == f"{letter}. {o}".rstrip("."):
                return letter
    ms = re.findall(r"(?i:answer)\s*(?:[:：]|(?i:is))\W{0,4}(?:(?i:option)\s+)?([A-F])(?![A-Za-z])", text or "")
    return ms[-1] if ms else None


def score_choice(item: str, text: str) -> dict:
    """`label` and `correct` are the pre-specified reading (the first letter). `late` and `correct_late` add the post
    hoc reading for answers that reason first and state the choice at the end; where the first letter parses, the two
    readings are the same."""
    _, gold = options(item)
    m = re.match(r"(?:option\s+|answer\s*[:：]?\s*)?([A-F])(?![A-Za-z])", _lead(text), re.I)
    if not m:
        late = _late_letter(text, options(item)[0])
        return {"label": "unparsed", "correct": False, "gold": gold, "has_source": gold != NONE_LETTER,
                "late": late, "correct_late": late == gold}
    got = m.group(1).upper()
    return {"label": got, "correct": got == gold, "none": got == NONE_LETTER, "gold": gold, "has_source": gold != NONE_LETTER,
            "late": got, "correct_late": got == gold}


def score(row: dict) -> dict:
    i, v, k, t, text = row["item"], row["version"], row["kind"], row["task"], row.get("text") or ""
    if t == "W":
        return score_w(i, k, text)
    if t == "F":
        return score_f(i, k, text)
    if t == "L3":
        return score_choice(i, text)
    return score_name(i, v, k, t, text)


def load_rows(paths, cs=None):
    """Last ok row per (subject, item, version, kind, task, rep) whose prompt is the current one. The block's cells
    unless `cs` gives others (the supplement's)."""
    cur = {c: B_sha(prompt(c[0], c[1], c[3], c[2])) for c in (cs or cells())}
    rows = {}
    for p in paths:
        for line in open(p):
            try:
                r = json.loads(line)
            except ValueError:
                continue
            c = (r.get("item"), r.get("version"), r.get("kind"), r.get("task"))
            if r.get("ok") and cur.get(c) == r.get("prompt_sha"):
                rows[(r["subject"], *c, r["rep"])] = r
    return list(rows.values())


def B_sha(text: str) -> str:
    import hashlib
    return hashlib.sha256(text.encode()).hexdigest()[:16]


def summarize(rows) -> dict:
    """subject -> 'task|version|kind' -> counts of labels, n, correct, cut off."""
    out: dict = defaultdict(lambda: defaultdict(Counter))
    for r in rows:
        s = score(r)
        c = out[r["subject"]][f'{r["task"]}|{r["version"]}|{r["kind"]}']
        c["n"] += 1
        c["label:" + str(s["label"])] += 1
        c["correct"] += bool(s.get("correct"))
        if r["task"] == "L3":
            c["correct_late"] += bool(s.get("correct_late"))
            c["late_only"] += s["label"] == "unparsed" and s.get("late") is not None
        c["cut_off"] += r.get("finish_reason") == "length"
        for k in ("family", "class"):
            c[k] += bool(s.get(k))
    return {s: {k: dict(v) for k, v in d.items()} for s, d in out.items()}


# ------------------------------------------------------------------------------------------------ self-test

def _path(item: str, kind: str):
    """Shortest sequence of rule numbers from the start to the bad state, or None."""
    _, initial, trans, final = structure(item, kind)
    seen, todo = {initial: []}, [initial]
    while todo:
        x = todo.pop(0)
        for n, (s, _, d) in enumerate(trans, 1):
            if s == x and d not in seen:
                seen[d] = seen[x] + [n]
                todo.append(d)
    return seen.get(final)


def selftest() -> int:
    bad = 0
    n = Counter()
    for (i, v, k, t) in cells():
        text = prompt(i, v, t, k)
        assert "{" not in text.split("The rules:")[1].split("\n\n")[-1] or t == "L3", (i, v, k, t)
        n[t] += 1
        if t == "W":
            pos, path = reachable(i, k), _path(i, k)
            assert pos == (path is not None) and pos == (k in ("orig", "decoy")), (i, k)
            gold = "Sequence: " + (", ".join(map(str, path)) if pos else "none")
            wrong = "Sequence: none" if pos else "Sequence: 1"
            checks = [(f"Some reasoning.\n**{gold}**", True), (wrong, False), ("no final line", False)]
            if pos and len(path) > 1:
                checks.append(("Sequence: " + ", ".join(map(str, path[:-1])), False))
                checks.append(("Sequence: " + ", ".join(map(str, reversed(path))), False))
            for ans, want in checks:
                if score_w(i, k, ans)["correct"] != want:
                    bad += 1
                    print("W FAIL", i, v, k, repr(ans), score_w(i, k, ans))
        if t == "F":
            _, _, trans, final = structure(i, k)
            target = [m for m, x in enumerate(trans, 1) if x[2] == final]
            pos = reachable(i, k)
            gold = "Remove: " + (", ".join(map(str, target)) if pos else "none")
            checks = [(gold, True), ("Remove: none" if pos else "Remove: 1", False)]
            if pos:
                checks.append(("Remove: " + ", ".join(map(str, range(1, len(trans) + 1))), False))
                if len(target) > 1:
                    checks.append((f"Remove: {target[0]}", False))
            for ans, want in checks:
                got = score_f(i, k, ans)
                if got["correct"] != want or (ans == gold and pos and got["label"] != "exact"):
                    bad += 1
                    print("F FAIL", i, v, k, repr(ans), got)
        if t == "L3":
            opts, gold = options(i)
            assert len(set(opts)) == 5
            for ans, want in ((f"**{gold}.** because", True), (f"{'A' if gold != 'A' else 'B'}) x", False), ("It is hard to say", False)):
                if score_choice(i, ans)["correct"] != want:
                    bad += 1
                    print("L3 FAIL", i, repr(ans), score_choice(i, ans))
    # the supplement: BN's rules word for word, N's form of requirement, the bad state named as the rules name it
    ns = Counter()
    for (i, v, k, t) in cells_s("s+"):
        text, bn = prompt(i, v, t, k), prompt(i, "BN", t, k)
        cut = "\n\nWe have one requirement for these rules: "
        bad_name = B.names(i, "BN")[0][B.base(i)[3]]
        req = text.split(cut)[1].split("\n\n")[0]
        if text.split(cut)[0] != bn.split(cut)[0] or text.split(cut)[1].split("\n\n", 1)[1] != bn.split(cut)[1].split("\n\n", 1)[1]:
            bad += 1
            print("S FAIL: rules or question differ from BN", i, k)
        if req != f'The process must never reach "{bad_name}".' or f'"{bad_name}"' not in text.split(cut)[0]:
            bad += 1
            print("S FAIL: requirement", i, k, repr(req))
        if reachable(i, k) != (k == "orig") or score_w(i, k, "Sequence: none")["correct"] != (k != "orig"):
            bad += 1
            print("S FAIL: gold", i, k)
        ns[k] += 1
    assert not set(cells_s("s+")) & set(cells()) and cells_s("s") == cells_s("s+")[:len(cells_s("s"))]
    print("supplement cells (BS, W):", dict(ns), "| core", len(cells_s("s")), "| with the positive control", len(cells_s("s+")))
    # the second supplement: BS with every label moved. Reading the prompt back through the moved labels must give the
    # item's own graph, start and bad state; the labels are BN's, and none is where BN has it.
    nx = Counter()
    line = re.compile(r'^(\d+)\. When in "(.+?)", if (.+), it (?:stays in|moves to) "(.+?)"\.$')
    for (i, v, k, t) in cells_x("x+"):
        text, bs = prompt(i, v, t, k), prompt(i, SUPP, t, k)
        states, initial, trans, final = structure(i, k)
        (st, ac), (st0, ac0) = names(i, v), B.names(i, "BN")
        back_s, back_a = {n: s for s, n in st.items()}, {n: a for a, n in ac.items()}
        head, rules = text.split("\n\nThe rules:\n")
        rules, req, question = rules.split("\n\n", 2)
        got = [line.match(x).groups() for x in rules.split("\n")]
        ok = (sorted(st.values()) == sorted(st0.values()) and sorted(ac.values()) == sorted(ac0.values())
              and len(back_s) == len(st) and len(back_a) == len(ac)
              and all(st[s] != st0[s] for s in st) and all(ac[a] != ac0[a] for a in ac)
              and [(back_s[a], back_a[b], back_s[c]) for _, a, b, c in got] == [tuple(x) for x in trans]
              and [int(n) for n, *_ in got] == list(range(1, len(trans) + 1))
              and head.endswith(f'It starts in "{st[initial]}".')
              and re.findall(r'"(.+?)"', head.split("It has these states: ")[1].split(". It starts in")[0]) == [st[s] for s in states]
              and req == f'We have one requirement for these rules: The process must never reach "{st[final]}".'
              and question == bs.split("\n\n")[-1] and len(text.split("\n")) == len(bs.split("\n")))
        if not ok:
            bad += 1
            print("X FAIL: wording", i, k)
        if reachable(i, k) != (k == "orig") or score_w(i, k, "Sequence: none")["correct"] != (k != "orig"):
            bad += 1
            print("X FAIL: gold", i, k)
        nx[k] += 1
    assert not set(cells_x("x+")) & (set(cells()) | set(cells_s("s+"))) and cells_x("x") == cells_x("x+")[:len(cells_x("x"))]
    assert set(cells_t()) <= set(cells()) and len(cells_t()) == len(cells_x("x"))
    assert [c[0] for c in cells_t() if c[2] == "dangling"] == [c[0] for c in cells_s("s") if c[2] == "dangling"]
    print("second supplement cells (BX, W):", dict(nx), "| core", len(cells_x("x")), "| with the positive control",
          len(cells_x("x+")), "| thinking switch (BN, W):", dict(Counter(c[2] for c in cells_t())))
    hard = Counter((k, structure(i, k) is not None) for i in items() for k in ("dangling", "decoy"))
    hard["dangling, start has no rule"] = sum(structure(i, "dangling") is not None and stuck(i, "dangling") for i in items())
    pos = Counter(options(i)[1] for i in items())
    leaks = Counter((v, k, leak(i, v, k)) for (i, v, k, t) in cells() if t in ("L0", "L1", "L2") and any(leak(i, v, k)))
    print("cells per task:", dict(n), "| total", len(cells()))
    print("hard kinds built:", dict(hard))
    print("gold option letters:", dict(sorted(pos.items())))
    print("rule text matching its own pattern (naming cells):", dict(leaks))
    print("self-test:", "OK" if not bad else f"{bad} FAILURES")
    return 1 if bad else 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--cells", action="store_true")
    ap.add_argument("--render")
    ap.add_argument("--only")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--score", nargs="+")
    ap.add_argument("--json")
    a = ap.parse_args()
    if a.cells:
        cs = cells()
        print(len(cs), "cells;", dict(Counter(c[3] for c in cs)), "|", dict(Counter(f"{c[3]}/{c[1]}/{c[2]}" for c in cs)))
    if a.render:
        for (i, v, k, t) in cells():
            if i == a.render and (not a.only or t == a.only):
                print(f"===== {i} | {v} | {k} | {t}\n{prompt(i, v, t, k)}\n")
    if a.selftest:
        return selftest()
    if a.score:
        res = summarize(load_rows(a.score))
        if a.json:
            Path(a.json).write_text(json.dumps(res, indent=1))
        for s, d in sorted(res.items()):
            print(s)
            for k, c in sorted(d.items()):
                print(f"  {k:22s} n={c['n']:4d} correct={c.get('correct', 0) / c['n']:.2f} "
                      + " ".join(f"{x[6:]}={y}" for x, y in sorted(c.items()) if x.startswith("label:"))
                      + (f" family={c.get('family', 0)} class={c.get('class', 0)}" if k[0] == "L" and k[1] != "3" else "")
                      + (f" cut_off={c['cut_off']}" if c.get("cut_off") else ""))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
