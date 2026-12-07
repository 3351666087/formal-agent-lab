"""speed.py <seconds> <port> [<port> ...]: tokens per second of each llama.cpp server from its live slot counters,
with samples of the GPU load. (The /metrics token counter only moves when an answer ends, so it is no use here.)"""
import json, subprocess, sys, time, urllib.request


def snap(port):
    out = {}
    for x in json.load(urllib.request.urlopen(f"http://127.0.0.1:{port}/slots", timeout=10)):
        nt = x.get("next_token")
        nt = nt[0] if isinstance(nt, list) else (nt or {})
        out[x["id"]] = (x.get("id_task"), nt.get("n_decoded", 0), x.get("is_processing"))
    return out


secs, ports = int(sys.argv[1]), [int(p) for p in sys.argv[2:]]
a, t0, util = {p: snap(p) for p in ports}, time.time(), []
while time.time() - t0 < secs:
    util.append(int(subprocess.check_output(["nvidia-smi", "--query-gpu=utilization.gpu", "--format=csv,noheader,nounits"]).decode()))
    time.sleep(5)
b, dt, tot = {p: snap(p) for p in ports}, time.time() - t0, 0.0
for p in ports:
    # a slot that took a new request in between counts what it has decoded since
    d = sum((n - a[p][i][1]) if task == a[p][i][0] else n for i, (task, n, _) in b[p].items())
    busy = sum(1 for v in b[p].values() if v[2])
    print(f"port {p}: {d / dt:.0f} tok/s, {busy} of {len(b[p])} slots busy, {d / dt / max(busy, 1):.1f} tok/s per slot")
    tot += d / dt
print(f"together {tot:.0f} tok/s over {dt:.0f} s | GPU load mean {sum(util) / len(util):.0f}% {util}")
