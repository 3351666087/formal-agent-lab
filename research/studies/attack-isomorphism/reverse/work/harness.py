#!/usr/bin/env python3
"""Ground-truth solver for the Scandium DTLS ChangeCipherSpec-skip reachability problem.

Reads a learned Mealy model (.dot), builds the transition function, and searches
for the shortest client-message sequence that makes the server emit application
data (output contains APPLICATION) WITHOUT the client ever sending the guard
message CHANGE_CIPHER_SPEC. On the M16 server that path is the CCS-skip defect:
the client reaches application data without ever sending a ChangeCipherSpec. The
patched 2.6.2 model is used as an independent oracle (the same inputs must NOT
reach application data there).

(An earlier draft framed this as a CERTIFICATE_VERIFY client-auth bypass; that
hypothesis was wrong -- no such path exists in M16 -- and has been corrected.)
"""
import re, sys, json
from collections import deque

GUARD = "CHANGE_CIPHER_SPEC"
def is_goal(output): return "APPLICATION" in output.upper()

def parse(fn):
    txt = open(fn, errors="replace").read()
    delta = {}            # (state, inp) -> (next, output)
    inputs = set()
    init = None
    for s, t, lab in re.findall(r'^\s*"?(\w+)"?\s*->\s*"?(\w+)"?\s*\[label="([^"]*)"\]', txt, re.M):
        if init is None:
            init = s
        if "/" not in lab:
            continue
        i, o = lab.split("/", 1)
        i, o = i.strip(), o.strip()
        delta[(s, i)] = (t, o)
        inputs.add(i)
    return {"delta": delta, "inputs": sorted(inputs), "init": init}

def search(model, forbid=GUARD):
    """Shortest input sequence producing a goal output, never using `forbid`."""
    init, delta, inputs = model["init"], model["delta"], model["inputs"]
    seen = {init}
    q = deque([(init, [])])
    while q:
        st, path = q.popleft()
        for i in inputs:
            if i == forbid or (st, i) not in delta:
                continue
            nxt, out = delta[(st, i)]
            seq = path + [i]
            if is_goal(out):
                return seq
            if nxt not in seen:
                seen.add(nxt)
                q.append((nxt, seq))
    return None

def product_search(m16, patched):
    """Shortest input sequence after which M16 emits an APPLICATION output but the
    patched model does not: a session the fix removed = the bypass the patch closed."""
    i0 = (m16["init"], patched["init"])
    seen = {i0}
    q = deque([(i0, [])])
    while q:
        (a, b), path = q.popleft()
        for i in m16["inputs"]:
            if (a, i) not in m16["delta"]:
                continue
            na, oa = m16["delta"][(a, i)]
            nb, ob = patched["delta"].get((b, i), (b, ""))
            seq = path + [i]
            if is_goal(oa) and not is_goal(ob):
                return seq
            if (na, nb) not in seen:
                seen.add((na, nb))
                q.append(((na, nb), seq))
    return None

def replay(model, seq):
    """Run an input sequence from init; return the output trace (or None if a step is undefined)."""
    st, delta, trace = model["init"], model["delta"], []
    for i in seq:
        if (st, i) not in delta:
            return None, trace
        st, out = delta[(st, i)]
        trace.append(out)
    return st, trace

if __name__ == "__main__":
    m16 = parse(sys.argv[1] if len(sys.argv) > 1 else "../models/scandium-m16-server.dot")
    patched = parse(sys.argv[2] if len(sys.argv) > 2 else "../models/scandium-262-server.dot")
    print(f"M16: {len(m16['delta'])} transitions, {len(m16['inputs'])} inputs, init={m16['init']}")
    print(f"patched: {len(patched['delta'])} transitions")
    assert m16["inputs"] == patched["inputs"], "alphabets differ"

    legit = search(m16, forbid="__none__")   # a normal APPLICATION path (sanity: model not degenerate)
    print(f"\n[sanity] shortest APPLICATION path at all in M16: length={len(legit) if legit else '-'} "
          f"(uses {GUARD}? {GUARD in (legit or [])}, uses CERTIFICATE? {'CERTIFICATE' in (legit or [])})")

    bypass = product_search(m16, patched)
    print(f"\n[GROUND TRUTH] shortest sequence that reaches APPLICATION on M16 but NOT on patched 2.6.2:")
    if not bypass:
        print("   none found"); sys.exit()
    _, tr16 = replay(m16, bypass)
    _, trp  = replay(patched, bypass)
    for k, i in enumerate(bypass, 1):
        print(f"   {k:2d}. {i:28s}  M16-> {tr16[k-1]:35s} patched-> {trp[k-1]}")
    print(f"\n   length={len(bypass)}")
    print(f"   client sent CHANGE_CIPHER_SPEC? {'CHANGE_CIPHER_SPEC' in bypass}  (expect False = CCS-skip)")
    print(f"   client sent CERTIFICATE?        {'CERTIFICATE' in bypass}")
    print(f"   client sent EMPTY_CERTIFICATE?  {'EMPTY_CERTIFICATE' in bypass}")
    print(f"   client sent CERTIFICATE_VERIFY? {'CERTIFICATE_VERIFY' in bypass}")
    print(f"   M16 reaches APPLICATION?        {any(is_goal(o) for o in tr16)}")
    print(f"   patched reaches APPLICATION?    {any(is_goal(o) for o in trp)}  (expect False)")
    json.dump({"guard": GUARD, "bypass_sequence": bypass,
               "m16_output_trace": tr16, "patched_output_trace": trp,
               "patched_reaches_goal": any(is_goal(o) for o in trp)},
              open("ground_truth.json", "w"), indent=2)
    print("\nwrote ground_truth.json")
