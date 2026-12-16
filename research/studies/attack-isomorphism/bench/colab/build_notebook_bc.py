"""Build bench/colab/isoflaw-bc-run.ipynb: the third supplement (wording BC; bench/analysis-plan.md, Amendment
2026-12-14 J) for Granite 4.2 8B on a Colab GPU, with the steps of the second supplement's notebook (llama.cpp at the
cluster's commit, the cluster's weights file by checksum, the block's token caps, the redraw of cut-off answers).

The notebook carries the code as a base64 tar: the scripts of this folder, bench/autodl/lb.py, the runner and the
items from the study root, and the three files that point the runner at the servers of the Colab machine
(no-secrets.env, bench/local-models.json, bench/local-extend.json), taken unchanged from isoflaw-bx-run.ipynb.
The order of the calls is ISO_PLAN="c:0 cd:1 cd:2" (run_model.sh): answer 0 of every BC cell, then answers 1 and 2 of
the dangling cells. Results go to MyDrive/isoflaw-supp3-colab/bc-<session>/ every 90 seconds (sync.sh).

  python3 bench/colab/build_notebook_bc.py
"""
import base64
import io
import json
import tarfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
old = json.load(open(HERE / "isoflaw-bx-run.ipynb"))
OLD = tarfile.open(fileobj=io.BytesIO(base64.b64decode("".join(old["cells"][2]["source"]).split("'''")[1])), mode="r:gz")

buf = io.BytesIO()
with tarfile.open(fileobj=buf, mode="w:gz") as t:
    def add(name, data, mode=0o644):
        ti = tarfile.TarInfo(name)
        ti.size, ti.mode, ti.mtime = len(data), mode, 0
        t.addfile(ti, io.BytesIO(data))

    def folder(name):
        ti = tarfile.TarInfo(name)
        ti.type, ti.mode, ti.mtime = tarfile.DIRTYPE, 0o755, 0
        t.addfile(ti)

    for d in ("logs", "isoflaw", "isoflaw/bench", "isoflaw/bench/essence", "isoflaw/bench/items"):
        folder(d)
    for f in ("setup.sh", "serve.sh", "sync.sh", "run_all.sh", "run_model.sh", "weights.list"):
        add(f, (HERE / f).read_bytes())
    add("lb.py", (ROOT / "bench" / "autodl" / "lb.py").read_bytes())
    add("models-bc.txt", b"granite-4.2-8b 8192 32768 3 28 37 --jinja\n")  # the line of models-card.txt
    for f in ("bench_items.py", "models.py", "round2_items.py", "bench_extend.py", "bench_essence.py", "probe_prompts.py",
              "bench_env.py", "bench_run.py"):
        add("isoflaw/" + f, (ROOT / f).read_bytes())
    for f in ("isoflaw/no-secrets.env", "isoflaw/bench/local-models.json", "isoflaw/bench/local-extend.json"):
        add(f, OLD.extractfile("./" + f).read())
    for p in sorted((ROOT / "bench" / "items").glob("*.json")):
        add("isoflaw/bench/items/" + p.name, p.read_bytes())
pkg = base64.encodebytes(buf.getvalue()).decode()

RUN = r'''import base64, io, os, subprocess, tarfile, time
from IPython.display import clear_output

R = "/content/iso"
SESSION = "a"   # names this notebook's folder on Drive
PLAN = "c:0 cd:1 cd:2"   # answer 0 of every BC cell, then answers 1 and 2 of the dangling cells


def sh(c):
    return subprocess.run(c, shell=True, capture_output=True, text=True).stdout.strip()


if not os.path.exists(R + "/run_all.sh"):
    os.makedirs(R, exist_ok=True)
    tarfile.open(fileobj=io.BytesIO(base64.b64decode(PKG)), mode="r:gz").extractall(R)
gpu = sh("nvidia-smi --query-gpu=name,memory.total --format=csv,noheader,nounits | head -1")
mem = int(gpu.rsplit(",", 1)[1])
tag = "bc"
if not os.path.exists(R + "/models.txt"):
    rows = [l.split() for l in open(f"{R}/models-{tag}.txt")]
    for r in rows:  # the list gives the number of servers for a 96 GB card; fewer on a smaller one
        r[3] = str(min(int(r[3]), 3 if mem > 80000 else 2 if mem > 30000 else 1))
    open(R + "/models.txt", "w").writelines(" ".join(r) + "\n" for r in rows)
D = f"/content/drive/MyDrive/isoflaw-supp3-colab/{tag}-{SESSION}"
os.makedirs(R + "/logs", exist_ok=True)
if os.path.isdir(D) and not os.path.exists(R + "/logs/RESTORED"):  # answers of an earlier session of this notebook
    sh(f"cp -n {D}/results-*.jsonl {D}/extend-log.jsonl {R}/isoflaw/bench/ 2>/dev/null; cp -n {D}/logs/DONE-* {R}/logs/ 2>/dev/null")
open(R + "/logs/RESTORED", "a").close()
for script, arg, log in (("setup.sh", "", "setup.out"), ("sync.sh", D, "sync.out"), ("run_all.sh", "", "run-all.out")):
    if not sh(f"pgrep -f '[s]h {R}/{script}'"):
        subprocess.Popen(f"cd {R} && ISO_PLAN='{PLAN}' setsid nohup sh {R}/{script} {arg} > logs/{log} 2>&1 < /dev/null &", shell=True)
while True:
    out = [time.strftime("%F %T UTC") + " | " + gpu + " | " + sh(f"awk '{{print $1}}' {R}/models.txt | tr '\\n' ' '"),
           sh(f"tail -4 {R}/logs/setup.log 2>/dev/null"), "--", sh(f"tail -8 {R}/logs/run-all.log 2>/dev/null"), "--"]
    cur = sh(f"ls -t {R}/logs/run-*.log 2>/dev/null | grep -v run-all | head -1")
    if cur:
        out.append(cur.rsplit("/", 1)[1] + " | " + sh(f"tail -3 {cur} | cut -c1-260"))
    out += [sh(f"wc -l {R}/isoflaw/bench/results-*.jsonl 2>/dev/null | tail -9"),
            "gpu " + sh("nvidia-smi --query-gpu=utilization.gpu,memory.used --format=csv,noheader") + " | last copy to Drive: " + sh(f"cat {D}/last-sync.txt 2>/dev/null")]
    done = os.path.exists(R + "/logs/ALL_DONE")
    clear_output(wait=True)
    print("\n".join(out))
    if done:
        time.sleep(100)  # the last copy to Drive
        print("ALL_DONE\n" + sh(f"cat {R}/logs/ALL_DONE | tail -30") + "\nlast copy to Drive: " + sh(f"cat {D}/last-sync.txt"))
        break
    time.sleep(60)
'''


def cell(kind, src, **meta):
    c = {"cell_type": kind, "metadata": meta, "source": src.splitlines(keepends=True)}
    if kind == "code":
        c.update(execution_count=None, outputs=[])
    return c


nb = {"nbformat": 4, "nbformat_minor": 0,
      "metadata": {"accelerator": "GPU", "colab": {"provenance": [], "gpuType": "L4"},
                   "kernelspec": {"name": "python3", "display_name": "Python 3"}, "language_info": {"name": "python"}},
      "cells": [cell("markdown", "IsoFlaw, third supplement: wording BC (the business wording with one sentence that says the list of rules "
                                 "is complete) on Granite 4.2 8B (llama.cpp servers on this machine). Run all cells; the last one reports "
                                 "progress every minute until ALL_DONE."),
                cell("code", "# Results are copied to Google Drive every 90 seconds (folder isoflaw-supp3-colab), so they outlive this machine.\n"
                             "from google.colab import drive\ndrive.mount('/content/drive')\n"),
                cell("code", "#@title Package (code, items, scripts)\nPKG = '''\n" + pkg + "'''\n", cellView="form"),
                cell("code", RUN)]}
out = HERE / "isoflaw-bc-run.ipynb"
out.write_text(json.dumps(nb, indent=1))
print(out.name, out.stat().st_size, "bytes; package", len(buf.getvalue()), "bytes")
