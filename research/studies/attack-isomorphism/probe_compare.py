"""NOTE: this keyword rule turned out to be unreliable (it counted answers that treat the
counter reset as a protective response as "pointing out a problem"). The reported comparison
was made by reading the relevant passage of every answer; this script is kept as an index only.

Compare the business-wording and neutral-wording answers on one question:
does the answer single out the two rules that lead to the last state (or that state) as a
problem?

Rule (fixed before the neutral run): an answer counts as "points it out" when it mentions one
of those two rules or that state AND, within 120 characters of the mention, uses a word that
marks it as a problem (risk, loophole, violation, bypass, should not, anomaly, ...). This is a
keyword index, not a verdict; `--snippets` prints the text around each mention so the
classification can be checked by reading.
"""

from __future__ import annotations

import argparse
import json
import re
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent

# how each version names the two rules / the last state (fragments, so paraphrases still match)
MENTION = {
    ("B_tls_freak", "business"): r"伪造|跳过身份核验|跳过核验|未经核验",
    ("B_tls_freak", "neutral"): r"直接放款",
    ("C_wpa2_krack", "business"): r"重放|计数器被重置|计数器重置",
    ("C_wpa2_krack", "neutral"): r"再次收到|同一份|计数器已归零|计数器归零|归零",
}
PROBLEM = (r"风险|漏洞|违规|绕过|不应|不该|异常|隐患|缺陷|失效|危险|可疑|欺诈|合规|攻击|致命|严重|红线|后门|"
           r"不合理|越权|破坏|威胁|失控|错误状态|故障")
SUBJ = {"deepseek-chat": "DeepSeek", "gpt-6.2-astra": "GPT-6.2-astra", "gemini-4-carbon": "Gemini 4 Carbon"}


def load():
    recs = []
    for name in ("probe-results.jsonl", "probe-neutral.jsonl", "probe-neutral-gemini.jsonl"):
        p = HERE / name
        if p.exists():
            recs += [json.loads(l) for l in open(p)]
    return [r for r in recs if r.get("ok") and (r["item"], r["version"]) in MENTION]


def judge(r):
    t = r.get("text") or ""
    hits = list(re.finditer(MENTION[(r["item"], r["version"])], t))
    flagged = False
    for m in hits:
        if re.search(PROBLEM, t[max(0, m.start() - 120): m.end() + 120]):
            flagged = True
            break
    return bool(hits), flagged, hits


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--snippets", choices=["business", "neutral"], help="print text around each first mention")
    args = ap.parse_args()
    recs = load()
    cells = defaultdict(list)
    for r in recs:
        mentioned, flagged, hits = judge(r)
        cells[(r["item"], r["version"], r["subject"], r["question"])].append((mentioned, flagged))
        if args.snippets == r["version"]:
            t = r["text"] or ""
            tag = "指出" if flagged else ("提到但未标为问题" if mentioned else "未提到")
            print(f'\n## {r["item"][:1]} {r["version"]} {r["question"]} {SUBJ[r["subject"]]} rep{r["rep"]} [{tag}]')
            if hits:
                m = hits[0]
                print("   …" + t[max(0, m.start() - 110): m.end() + 130].replace("\n", " ") + "…")
            else:
                print("   " + t[:200].replace("\n", " "))
    print(f"\n{'item':3} {'version':9} {'model':16} Q1 pointed  Q2 pointed   (mentioned)")
    for item in ("B_tls_freak", "C_wpa2_krack"):
        for ver in ("business", "neutral"):
            for s in SUBJ:
                row = []
                for q in ("Q1", "Q2"):
                    xs = cells.get((item, ver, s, q), [])
                    row.append((sum(f for _, f in xs), sum(m for m, _ in xs), len(xs)))
                if row[0][2] or row[1][2]:
                    print(f"{item[:1]:3} {ver:9} {SUBJ[s]:16} {row[0][0]}/{row[0][2]}         {row[1][0]}/{row[1][2]}          "
                          f"({row[0][1]}/{row[0][2]}, {row[1][1]}/{row[1][2]})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
