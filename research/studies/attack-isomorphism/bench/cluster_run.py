"""Runs inside the school cluster (Job isoflaw/runner): for each small model, wait until its llama.cpp server is
healthy, run every missing call into bench/results-<model>.jsonl, then scale its server to zero and give the freed
GPUs to the unfinished models with the most time left. Models listed in bench/local-extend.json first get their
answers cut off by the token cap redrawn on a long-context server (bench_extend.py). Restart-safe."""
import json, os, re, ssl, statistics, subprocess, sys, threading, time, urllib.request
from pathlib import Path

SA = Path("/var/run/secrets/kubernetes.io/serviceaccount")
CFG = json.loads(Path("bench/local-models.json").read_text())
# ISOFLAW_SKIP: models left out of this run (comma-separated), such as one that runs on other hardware
CFG = {s: c for s, c in CFG.items() if s not in set(os.environ.get("ISOFLAW_SKIP", "").split(","))}
# models whose answers cut off by the token cap are redrawn on a long-context server after the main run (bench_extend.py)
EXT = json.loads(Path("bench/local-extend.json").read_text()) if Path("bench/local-extend.json").exists() else {}
# Requests kept in flight per llama.cpp slot. The Service sends each connection to a random pod of the model, so with
# exactly one request per slot about a third of the slots of multi-replica models sat idle (measured 2026-12-02).
# Extra requests wait in the server's queue; the client timeout for local servers is an hour.
OVERSUB = 2
MIN_HOURS = 0.75  # a model with less time left than this does not get a new replica (loading one takes minutes)
LOCK = threading.Lock()
REB = threading.Lock()  # one rebalance decision at a time, so two finishing models do not both read the same count
DONE = set()
PROCS = {}       # model -> its running bench_run process
RESTART = set()  # models whose bench_run was stopped on purpose to pick up more replicas (not a failed pass)


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def api(path, method="GET", body=None):
    req = urllib.request.Request(f"https://kubernetes.default.svc{path}", method=method,
                                 data=json.dumps(body).encode() if body is not None else None,
                                 headers={"Authorization": "Bearer " + (SA / "token").read_text(),
                                          "Content-Type": "application/merge-patch+json"})
    with urllib.request.urlopen(req, context=ssl.create_default_context(cafile=str(SA / "ca.crt")), timeout=30) as r:
        return json.loads(r.read())


def scale_path(s):
    return f"/apis/apps/v1/namespaces/isoflaw/deployments/{s.replace('.', '-')}/scale"


def replicas(s):
    return api(scale_path(s))["spec"].get("replicas") or 0


def healthy(url):
    try:
        return urllib.request.urlopen(url.rsplit("/v1", 1)[0] + "/health", timeout=10).status == 200
    except Exception:
        return False


def missing(s):
    out = subprocess.run([sys.executable, "bench_run.py", "--dry", "--subjects", s, "--out", f"bench/results-{s}.jsonl"],
                         capture_output=True, text=True).stdout
    m = re.search(r"'%s': (\d+)" % re.escape(s), out)
    return int(m.group(1)) if m else -1


def workers(s):
    try:
        r = max(1, replicas(s))
    except Exception as e:
        log(s, "could not read replicas:", e)
        r = 1
    return OVERSUB * CFG[s]["slots"] * r


def hours_left(s):
    """Little's law: throughput = requests in flight / mean latency, so time left = missing x latency / workers."""
    n = missing(s)
    if n <= 0:
        return 0.0
    lat = []
    f = Path(f"bench/results-{s}.jsonl")
    if f.exists():
        for line in f.read_text().splitlines()[-200:]:
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if r.get("ok") and r.get("latency_ms"):
                lat.append(r["latency_ms"] / 1000)
    mean = statistics.mean(lat) if len(lat) >= 20 else 300.0  # too few answers yet: assume a slow model
    return n * mean / workers(s) / 3600


def scale_to_zero(s):
    try:
        had = replicas(s)
        api(scale_path(s), "PATCH", {"spec": {"replicas": 0}})
        log(s, "server scaled to zero, freed", had, "GPU(s)")
        return had
    except Exception as e:
        log(s, "scale failed:", e)
        return 0


def rebalance(freed):
    """A model finished: hand each freed GPU to the unfinished model with the most time left, then restart that
    model's bench_run so its worker count matches the new replica count."""
    for _ in range(freed):
        time.sleep(90)  # let the finished pods release their GPUs
        with REB:
            if not add_replica():
                return


def add_replica():
    """Give one more replica to the unfinished model with the most time left. False when there is nothing to do."""
    try:
        pods = api("/api/v1/namespaces/isoflaw/pods")["items"]
        if any(p["status"].get("phase") == "Pending" and not p["spec"].get("nodeName") for p in pods):
            log("rebalance: a pod is still waiting for a GPU; stop")
            return False
        with LOCK:
            todo = [s for s in CFG if s not in DONE]
        ranked = sorted(((hours_left(s), s) for s in todo), reverse=True)
        log("rebalance: hours left", ", ".join(f"{s}={h:.1f}" for h, s in ranked))
        if not ranked or ranked[0][0] < MIN_HOURS:
            log("rebalance: nothing worth a new replica")
            return False
        s = ranked[0][1]
        n = replicas(s) + 1
        api(scale_path(s), "PATCH", {"spec": {"replicas": n}})
        log("rebalance:", s, "now", n, "replicas")
        with LOCK:
            p = PROCS.get(s)
            if p is not None:
                RESTART.add(s)
        if p is not None:
            p.terminate()  # its run loop starts again at once with workers for n replicas
        return True
    except Exception as e:
        log("rebalance failed:", e)
        return False


def placed(deploy):
    """Has any pod of this deployment been given a node (and so a GPU)?"""
    try:
        pods = api(f"/api/v1/namespaces/isoflaw/pods?labelSelector=app%3D{deploy}")["items"]
        return any(p["spec"].get("nodeName") for p in pods)
    except Exception:
        return False


def to_extend(s):
    out = subprocess.run([sys.executable, "bench_extend.py", "--subject", s, "--dry"], capture_output=True, text=True).stdout
    m = re.search(r"to extend: (\d+)", out)
    return int(m.group(1)) if m else -1


def extend(s):
    """Redraw s's answers cut off by the token cap on its long-context server. Returns the number of GPUs the server
    held when it was scaled back to zero, or None when there was nothing to redraw."""
    e = EXT[s]
    n = to_extend(s)
    log(s, "cut-off answers to redraw:", n)
    if n <= 0:
        return None
    path = f"/apis/apps/v1/namespaces/isoflaw/deployments/{e['deploy']}/scale"
    want = min(e["replicas"], -(-n // (OVERSUB * e["slots"])))  # no more replicas than its cut-off answers keep busy
    try:
        api(path, "PATCH", {"spec": {"replicas": want}})
        log(s, "long-context server scaled to", want, "replica(s)")
    except Exception as ex:
        log(s, "could not start the long-context server:", ex)
        return None
    # its pods may wait for GPUs that other models still hold; the hour to become healthy starts once one has a GPU
    t0, ok = None, True
    while not healthy(e["base_url"]):
        if t0 is None and placed(e["deploy"]):
            t0 = time.time()
        if t0 is not None and time.time() - t0 > 3600:
            log(s, "long-context server not healthy an hour after getting a GPU; redraw skipped")
            ok = False
            break
        time.sleep(60)
    if ok:
        for attempt in range(3):
            subprocess.call([sys.executable, "bench_extend.py", "--subject", s,
                             "--workers", str(OVERSUB * e["slots"] * want)])
            n = to_extend(s)
            log(s, "redraw pass", attempt, "left", n)
            if n == 0:
                break
    held = 0
    try:
        pods = api(f"/api/v1/namespaces/isoflaw/pods?labelSelector=app%3D{e['deploy']}")["items"]
        held = sum(1 for p in pods if p["spec"].get("nodeName"))
        api(path, "PATCH", {"spec": {"replicas": 0}})
        log(s, "long-context server scaled to zero, freed", held, "GPU(s)")
    except Exception as ex:
        log(s, "could not scale the long-context server down:", ex)
    return held


def run(s):
    if missing(s) == 0:
        log(s, "main run already complete")
    else:
        main_run(s)
    with LOCK:
        DONE.add(s)
    freed = scale_to_zero(s)
    if s in EXT:
        held = extend(s)  # its pods take the GPUs just freed, then the ones other models free while it runs
        if held is not None:
            freed = held
    rebalance(freed)


def main_run(s):
    url = CFG[s]["base_url"]
    while not healthy(url):
        time.sleep(60)
    log(s, "server healthy; missing", missing(s))
    failed = 0
    while failed < 6:
        w = workers(s)
        p = subprocess.Popen([sys.executable, "bench_run.py", "--subjects", s, "--out", f"bench/results-{s}.jsonl",
                              "--workers", str(w)])
        with LOCK:
            PROCS[s] = p
        rc = p.wait()
        with LOCK:
            PROCS.pop(s, None)
            restarted = s in RESTART
            RESTART.discard(s)
        n = missing(s)
        log(s, "pass ended:", "restart for more replicas" if restarted else f"rc={rc}", "| workers", w, "| missing", n)
        if n == 0:
            break
        if not restarted:
            failed += 1
            time.sleep(30)


# ISOFLAW_START ("model=replicas,..."): main servers to start first, for a run that begins with every server at zero
# (the supplement of 2026-12-07). A server that already has replicas, and a model with nothing missing, are left alone.
for spec in filter(None, os.environ.get("ISOFLAW_START", "").split(",")):
    s, n = spec.split("=")
    try:
        if s in CFG and replicas(s) == 0 and missing(s) != 0:
            api(scale_path(s), "PATCH", {"spec": {"replicas": int(n)}})
            log(s, "server started with", n, "replica(s)")
    except Exception as e:
        log(s, "could not start the server:", e)
ts = [threading.Thread(target=run, args=(s,)) for s in CFG]
[t.start() for t in ts]
[t.join() for t in ts]
log("all local models done")
