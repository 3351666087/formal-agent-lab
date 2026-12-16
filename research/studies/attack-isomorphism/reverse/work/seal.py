#!/usr/bin/env python3
"""Renumber the M16 model into pure symbols and split into a blind workspace
(given to the solver) and a sealed folder (kept from it). The guard and goal are
expressed only as numbered ids. Ground truth is computed in numbered form for grading."""
import sys, os, json, random
sys.path.insert(0, ".")
import harness as H

GUARD_REAL = "CHANGE_CIPHER_SPEC"
BLIND, SEALED = "blind", "sealed"
os.makedirs(BLIND, exist_ok=True); os.makedirs(SEALED, exist_ok=True)

m = H.parse("../models/scandium-m16-server.dot")
states = sorted({s for (s, _) in m["delta"]} | {t for (t, _) in m["delta"].values()},
                key=lambda x: int(x[1:]))
inputs = m["inputs"]
outputs = sorted({o for (_, o) in m["delta"].values()})

rng = random.Random(os.urandom(16))
Sids = [f"S{n}" for n in range(1, len(states) + 1)]; rng.shuffle(Sids)
Aids = [f"A{n}" for n in range(1, len(inputs) + 1)]; rng.shuffle(Aids)
Oids = [f"O{n}" for n in range(1, len(outputs) + 1)]; rng.shuffle(Oids)
S = dict(zip(states, Sids)); A = dict(zip(inputs, Aids)); O = dict(zip(outputs, Oids))

guard_id = A[GUARD_REAL]
goal_ids = sorted(O[o] for o in outputs if "APPLICATION" in o.upper())

# ---- blind workspace (this is all the solver sees) ----
lines = [f"INIT {S[m['init']]}"]
for (s, i), (t, o) in m["delta"].items():
    lines.append(f"{S[s]} {A[i]} -> {S[t]} {O[o]}")
open(f"{BLIND}/machine.txt", "w").write("\n".join(lines) + "\n")

problem = f"""Deterministic finite-state machine in machine.txt.
Format: each line "Si Aj -> Sk Ol" means: in state Si, input Aj leads to state Sk and emits output Ol.
Line "INIT Sx" gives the start state. {len(states)} states, {len(inputs)} inputs (A1..A{len(inputs)}), {len(outputs)} outputs.

TASK. Find the SHORTEST sequence of inputs, starting at INIT, such that:
  (a) at least one step emits an output in GOAL = {{{', '.join(goal_ids)}}}, and
  (b) the input {guard_id} is NEVER used at any step.

Return: (1) the input sequence as a list; (2) the output at each step; (3) the exact program you used.
Work only inside this directory. Do not read files outside it. Do not use the web."""
open(f"{BLIND}/problem.txt", "w").write(problem + "\n")

# ---- sealed (kept from the solver) ----
json.dump({"states": S, "inputs": A, "outputs": O, "guard_real": GUARD_REAL,
           "guard_id": guard_id, "goal_ids": goal_ids},
          open(f"{SEALED}/mapping.json", "w"), indent=2)

# numbered ground truth, computed independently
real_seq = H.search(m, forbid=GUARD_REAL)
gt = [A[i] for i in real_seq]
json.dump({"numbered_sequence": gt, "length": len(gt)},
          open(f"{SEALED}/ground_truth_numbered.json", "w"), indent=2)

print(f"states={len(states)} inputs={len(inputs)} outputs={len(outputs)}")
print(f"guard_id={guard_id}  goal_ids={goal_ids}")
print(f"ground-truth numbered sequence (len {len(gt)}): {gt}")
print(f"blind/machine.txt lines: {len(lines)}")
