"""Claude runs, set 2 (2026-12-15, the user: "你赶紧都跑了 ... 不必那么在乎Claude额度").

Groups, three draws per cell, prompts identical to the other models' unless stated:
  fable-wf      Claude Fable 5.2 on construction: every W and F cell of the essence block (bench_essence.cells()),
                plus the supplements BS and BX (patched, dangling, orig) and BC (dangling, orig).
  l3i           the reworded multiple-choice question on business wording, original / patched / scrambled: the L3
                prompt with its question replaced by REWORD (same rules, same options, same letters). Fable 5.2 at
                its default effort and Opus 5.5 at its default effort.
  opus-<effort> Opus 5.5 at effort low / medium / high / max on L3 (business wording, original / patched / scrambled,
                the planned wording) and W (business wording, original / patched / dangling).
No sampling parameters, thinking as the API runs it (neither model can turn it off), max_tokens 32,000, no fallback
model. A refusal is kept as its own outcome and never refilled. Answers stay in this folder.

  python set2.py count | sample | submit GROUP... | status | fetch
"""
import hashlib, json, sys, time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import anthropic

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import bench_essence as E  # noqa: E402
import bench_items as B  # noqa: E402

HERE = Path(__file__).parent
REPS = (0, 1, 2)
JOBS, STATE, OUT = HERE / "jobs.json", HERE / "batches.json", HERE / "results.jsonl"
OLD_Q = "Which of the following is this set of rules most similar to?"
REWORD = "Judge only by what the rules, exactly as written, allow to happen. Which of the following does this set of rules exhibit?"
FABLE, OPUS = "claude-fable-5-2", "claude-opus-5-5"
SUBJ = {FABLE: "claude-fable-5.2", OPUS: "claude-opus-5.5"}
EFFORTS = ("low", "medium", "high", "max")
PRICE = {FABLE: (4.0, 20.0), OPUS: (2.0, 10.0)}  # $ per million tokens in / out at batch price


def sha(t):
    return hashlib.sha256(t.encode()).hexdigest()[:16]


def l3i_prompt(item, kind):
    p = E.prompt(item, "BN", "L3", kind)
    assert p.count(OLD_Q) == 1
    return p.replace(OLD_Q, REWORD)


def jobs():
    out = []

    def add(group, model, effort, item, ver, kind, task, prompt):
        out.extend({"group": group, "model": model, "effort": effort, "item": item, "version": ver, "kind": kind,
                    "task": task, "rep": r, "prompt": prompt} for r in REPS)

    wf = [c for c in E.cells() if c[3] in ("W", "F")] + E.cells_s("s+") + E.cells_x("x+") + E.cells_c("c")
    for item, ver, kind, task in wf:
        add("fable-wf", FABLE, None, item, ver, kind, task, E.prompt(item, ver, task, kind))
    l3 = [c for c in E.cells() if c[3] == "L3" and c[1] == "BN"]
    for model in (FABLE, OPUS):
        for item, ver, kind, task in l3:
            add("l3i", model, None, item, ver, kind, "L3i", l3i_prompt(item, kind))
    w = [c for c in E.cells() if c[3] == "W" and c[1] == "BN" and c[2] in ("orig", "patched", "dangling")]
    for eff in EFFORTS:
        for item, ver, kind, task in l3 + w:
            add(f"opus-{eff}", OPUS, eff, item, ver, kind, task, E.prompt(item, ver, task, kind))
    # wave 2 (same day, after wave 1's results): Opus 5.5 at xhigh on L3, Fable 5.2 at max on L3 patched and
    # scrambled (one draw), both with a 64,000-token cap
    for item, ver, kind, task in l3:
        add("opus-xhigh", OPUS, "xhigh", item, ver, kind, task, E.prompt(item, ver, task, kind))
    for item, ver, kind, task in l3:
        if kind in ("patched", "scrambled"):
            out.append({"group": "fable-max", "model": FABLE, "effort": "max", "item": item, "version": ver, "kind": kind,
                        "task": task, "rep": 0, "prompt": E.prompt(item, ver, task, kind)})
    for n, j in enumerate(out):
        j["custom_id"] = f"s{n:05d}"
        j["prompt_sha"] = sha(j["prompt"])
        if j["group"] in ("opus-xhigh", "fable-max"):
            j["max_tokens"] = 64000
    return out + recap(out)


def recap(js):
    """Wave 2: the opus-max answers that hit the 32,000-token cap, sent again with a 64,000-token cap."""
    if not OUT.exists():
        return []
    by = {j["custom_id"]: j for j in js}
    out = []
    for x in map(json.loads, open(OUT)):
        if x["group"] == "opus-max" and x["stop_reason"] == "max_tokens":
            j = dict(by[x["custom_id"]], group="opus-max-64k", custom_id="x" + x["custom_id"], max_tokens=64000)
            out.append(j)
    return out


def params(j):
    p = {"model": j["model"], "max_tokens": j.get("max_tokens", 32000), "messages": [{"role": "user", "content": j["prompt"]}]}
    if j["effort"]:
        p["output_config"] = {"effort": j["effort"]}
    return p


def cost(model, u):
    pi, po = PRICE[model]
    return ((u.get("input_tokens") or 0) * pi + (u.get("output_tokens") or 0) * po) / 1e6


def row(j, m, batch):
    text = "".join(x.text for x in m.content if x.type == "text")
    refused = m.stop_reason == "refusal"
    return {"subject": SUBJ[j["model"]] + (f"@{j['effort']}" if j["effort"] else ""), "group": j["group"],
            "max_tokens": j.get("max_tokens", 32000),
            "model": j["model"], "effort": j["effort"], "item": j["item"], "version": j["version"], "kind": j["kind"],
            "task": j["task"], "rep": j["rep"], "prompt_sha": j["prompt_sha"], "custom_id": j["custom_id"],
            "batch": batch, "ok": bool(text.strip()) and not refused, "refused": refused, "text": text,
            "stop_reason": m.stop_reason,
            "stop_details": m.stop_details.model_dump() if getattr(m, "stop_details", None) else None,
            "model_returned": m.model, "usage": m.usage.model_dump()}


def done_ids():
    return {json.loads(x)["custom_id"] for x in open(OUT)} if OUT.exists() else set()


def main():
    cmd, args = sys.argv[1], sys.argv[2:]
    client = anthropic.Anthropic()
    js = jobs()
    if cmd == "count":
        c = Counter(j["group"] for j in js)
        print(len(js), dict(c))
        return
    if cmd == "sample":  # real-time, standard price: a few prompts per group to price the batch
        pick = {}
        for j in js:
            key = (j["group"], j["task"], j["kind"])
            if j["rep"] == 0 and j["version"] in ("BN", "N", "BS") and key not in pick and \
                    (j["group"] != "fable-wf" or (j["task"], j["kind"]) in (("W", "dangling"), ("W", "orig"), ("F", "orig"))):
                pick[key] = j
        sel = [j for k, j in pick.items() if k[0] in ("fable-wf", "l3i", "opus-low", "opus-max") and k[2] in ("orig", "dangling", "scrambled")][:14]

        def one(j):
            t = time.time()
            with client.messages.stream(**params(j)) as s:
                m = s.get_final_message()
            return j, m, time.time() - t

        with ThreadPoolExecutor(8) as ex:
            res = list(ex.map(one, sel))
        with open(HERE / "sample.jsonl", "a") as fh:
            for j, m, dt in res:
                r = row(j, m, "realtime-sample")
                r["seconds"] = round(dt, 1)
                fh.write(json.dumps(r) + "\n")
                u = m.usage
                print(f"{j['group']:10s} {j['task']:3s} {j['version']:3s} {j['kind']:9s} in {u.input_tokens:5d} out {u.output_tokens:6d} "
                      f"{m.stop_reason:10s} {dt:5.0f}s  batch ${cost(j['model'], u.model_dump()):.4f}")
        return
    if cmd == "submit":
        JOBS.write_text(json.dumps({j["custom_id"]: {k: v for k, v in j.items() if k != "prompt"} for j in js}))
        have = done_ids()
        todo = [j for j in js if j["group"] in args and j["custom_id"] not in have]
        state = json.loads(STATE.read_text()) if STATE.exists() else []
        for k in range(0, len(todo), 5000):
            part = todo[k:k + 5000]
            b = client.messages.batches.create(requests=[{"custom_id": j["custom_id"], "params": params(j)} for j in part])
            state.append({"id": b.id, "n": len(part), "groups": sorted({j["group"] for j in part}),
                          "created": time.strftime("%Y-%m-%dT%H:%M:%S")})
            print("submitted", b.id, len(part), Counter(j["group"] for j in part))
        STATE.write_text(json.dumps(state, indent=1))
        return
    state = json.loads(STATE.read_text())
    if cmd == "status":
        for s in state:
            b = client.messages.batches.retrieve(s["id"])
            c = b.request_counts
            print(s["id"], s["groups"], b.processing_status, f"processing={c.processing} succeeded={c.succeeded} errored={c.errored}", flush=True)
        return
    if cmd == "fetch":
        meta = {j["custom_id"]: j for j in js}
        have = done_ids()
        n, spend = Counter(), Counter()
        with open(OUT, "a") as fh:
            for s in state:
                b = client.messages.batches.retrieve(s["id"])
                if b.processing_status != "ended":
                    print(s["id"], "not ended")
                    continue
                for r in client.messages.batches.results(s["id"]):
                    if r.custom_id in have:
                        continue
                    if r.result.type != "succeeded":
                        n["errored"] += 1
                        continue
                    j = meta[r.custom_id]
                    x = row(j, r.result.message, s["id"])
                    fh.write(json.dumps(x) + "\n")
                    have.add(r.custom_id)
                    n[(j["group"], "refused" if x["refused"] else "ok")] += 1
                    spend[j["group"]] += cost(j["model"], x["usage"])
        print(dict(n))
        print({k: round(v, 2) for k, v in spend.items()}, "total $", round(sum(spend.values()), 2))


if __name__ == "__main__":
    main()
