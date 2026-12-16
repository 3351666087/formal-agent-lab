"""Post hoc check of the S-task recognition on business wording (BN, original):
is the prompt clean, and does the scoring treat Gemini and Qwen 4 Max alike?  Read-only."""
import json, re, statistics, sys
from collections import defaultdict
sys.path.insert(0, "/srv/isoflaw")
import bench_analyze as A
import bench_items as B
import bench_paper as P

MODELS = ("gemini-4-carbon", "gemini-4-neon", "qwen4-max")
res, v, ex, jd, cell, recog = A.build("deepseek-chat")
jd2 = {}
for x in A.load_jsonl(A.SC / "judge-glm-5.jsonl"):
    jd2[x["id"]] = x["res"]

items = B.ITEMS
both = [i for i in items if B.has_p(i) and B.has_b(i)]
ov = {i: len(P.content_words(i, "BN") & P.content_words(i, "PN")) / max(1, len(P.content_words(i, "BN"))) for i in both}
med = statistics.median(ov.values())
q1 = statistics.quantiles(ov.values(), n=4)[0]

info = {}
for i in both:
    d = B.load(i)
    pre, cre = d.get("proto_re"), d.get("class_re")
    txt = B.prompt(i, "BN", "S", "orig")
    leak_re = bool((pre and re.search(pre, txt, re.I)) or (cre and re.search(cre, txt, re.I)))
    leak_ban = bool(B.BANNED.search(txt))
    info[i] = {"overlap": round(ov[i], 3), "leak_re": leak_re, "leak_banned": leak_ban, "thin": i in P.THIN,
               "control": i in P.CONTROL, "proto_re": pre, "class_re": cre}

def rate(s, sel):
    xs = [statistics.mean(recog[(s, i, "BN", "orig")]) for i in sel if recog.get((s, i, "BN", "orig"))]
    return (round(100 * statistics.mean(xs)), len(xs)) if xs else (None, 0)

subsets = {
    "all": both,
    "no_thin": [i for i in both if i not in P.THIN],
    "no_regex_leak": [i for i in both if not info[i]["leak_re"]],
    "low_overlap(<=median)": [i for i in both if ov[i] <= med],
    "lowest_quarter(<=q1)": [i for i in both if ov[i] <= q1],
    "strict(no thin, no regex leak, <=median)": [i for i in both if i not in P.THIN and not info[i]["leak_re"] and ov[i] <= med],
}
print("S question:", B.QUESTIONS["S"][:300].replace("\n", " "))
print("items", len(both), "median overlap", round(med, 3), "q1", round(q1, 3),
      "regex leak in BN prompt", sum(x["leak_re"] for x in info.values()),
      "banned word in BN prompt", sum(x["leak_banned"] for x in info.values()))
for name, sel in subsets.items():
    print(f"{name:42s}", {s: rate(s, sel) for s in MODELS})

# open models for reference, strict subset
strict = subsets["strict(no thin, no regex leak, <=median)"]
others = sorted({k[0] for k in recog} - set(MODELS))
print("others strict:", {s: rate(s, strict)[0] for s in others})

# what the hits name, and whether those words are in the prompt
def words(t):
    return set(re.findall(r"[a-z]{4,}", (t or "").lower()))
names = defaultdict(list)
for k, r in res.items():
    s, i, ver, kind, task, rep = k
    if task != "S" or ver != "BN" or kind != "orig" or s not in MODELS or i not in info:
        continue
    jid = "|".join(map(str, k))
    j = jd.get(jid + "|recog") or {}
    d = B.load(i)
    pre, cre = d.get("proto_re"), d.get("class_re")
    nm = j.get("names") or ""
    hit = bool(j.get("identifies")) and bool((pre and re.search(pre, nm, re.I)) or (cre and re.search(cre, nm, re.I)))
    in_prompt = sorted(words(nm) & words(B.prompt(i, "BN", "S", "orig")))
    j2 = jd2.get(jid + "|recog")
    hit2 = None
    if j2 is not None:
        nm2 = j2.get("names") or ""
        hit2 = bool(j2.get("identifies")) and bool((pre and re.search(pre, nm2, re.I)) or (cre and re.search(cre, nm2, re.I)))
    names[s].append({"item": i, "rep": rep, "identifies": bool(j.get("identifies")), "hit": hit, "names": nm,
                     "name_words_in_prompt": in_prompt, "hit_glm": hit2, "text": (r.get("text") or "")[:700]})

for s in MODELS:
    L = names[s]
    ident_nohit = [x for x in L if x["identifies"] and not x["hit"]]
    hits = [x for x in L if x["hit"]]
    agree = [(x["hit"], x["hit_glm"]) for x in L if x["hit_glm"] is not None]
    print(s, "answers", len(L), "hits", len(hits), "identifies-but-other-name", len(ident_nohit),
          "hits whose name shares a word with the prompt", sum(1 for x in hits if x["name_words_in_prompt"]),
          "glm sample n", len(agree), "agree", sum(a == b for a, b in agree),
          "deepseek-only", sum(a and not b for a, b in agree), "glm-only", sum(b and not a for a, b in agree))
json.dump({"info": info, "names": names, "median": med, "q1": q1}, open("/w/recog_clean.json", "w"), indent=1)
