"""Direct (online) Gemini calls on Vertex global, running next to the batch cycle (bench_batch.cycle).

Added 2026-12-03 ~10:30 Beijing (user: "Do both"). A probe of 8 tiny calls per model on global just before: Carbon 4
succeeded and 4 got HTTP 429, Neon 0 of 8 (on 2026-12-02 afternoon Carbon had 1 of 8). Rejected calls are not billed;
an answer costs about twice the batch price (~$0.04 for Carbon). Calls go breadth-first, each cell's first missing
answer before any second, the same order as the batch submissions, so the two channels mostly work on the same calls
and a burst from either fills cells; the few answers both channels deliver for the same call are billed twice and the
extra one is dropped. Answers go to bench/results-gemini-online.jsonl (read by bench_score with the other results
files); answer numbers are worked out under bench_batch.results_lock, which the batch collect also holds.

  python bench_gemini_online.py --subject gemini-4-carbon --workers 4 --budget 120
Stops when every cell has its answers or when its own estimated spend reaches --budget dollars (spend so far is read
back from the output file, so a restart continues the count). Log lines every 5 minutes.

env GEMINI_ONLINE_API=aistudio (2026-12-03 ~20:35 Beijing, user: "Gemini那个能收回吗，这也太慢了，走正常API调用呢"): the
last AI Studio batch refill (43 Neon calls) sat 30 minutes with nothing done, so it was cancelled and the remaining
calls go to the standard Gemini Developer API with the user's own key (env GEMINI_API_KEY), at the standard price
(twice the batch price), backend "aistudio-online", maxOutputTokens 65,536 as on Vertex. The prompt Gemini 4 blocks at
input is skipped, and calls the stopped Deferred runner left open count as missing, as in bench_gemini_aistudio_batch.
"""

from __future__ import annotations

import argparse
import os
import json
import random
import sys
import threading
import time
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bench_batch as B  # noqa: E402
import bench_run as BR  # noqa: E402
from bench_env import load_env  # noqa: E402
from bench_items import cells, prompt  # noqa: E402

PRICE = {"gemini-4-carbon": (4.0, 20.0), "gemini-4-neon": (3.0, 15.0)}  # $ per million tokens in / out, online, global
AISTUDIO = os.environ.get("GEMINI_ONLINE_API") == "aistudio"
BACKEND = "aistudio-online" if AISTUDIO else "vertex-online"
BLOCKED = {"3aa6e2b6676a3d81"}  # N43_dns_rebinding PN R: Gemini 4 blocks it at input on every channel


def cost(subject, usage):
    pi, po = PRICE[subject]
    return ((usage.get("prompt_tokens") or 0) * pi
            + ((usage.get("output_tokens") or 0) + (usage.get("reasoning_tokens") or 0)) * po) / 1e6


class Runner:
    def __init__(self, env, subject, workers, budget):
        self.env, self.subject, self.workers, self.budget = env, subject, workers, budget
        self.lock = threading.Lock()
        self.queue, self.inflight = [], Counter()
        self.stats = Counter()
        self.spent = sum(cost(subject, r.get("usage") or {}) for r in self._rows(B.ONLINE)
                         if r.get("ok") and r["subject"] == subject and r.get("backend") == BACKEND)
        self.groups = {}
        for (i, v, k, t) in cells():
            p = prompt(i, v, t, k)
            self.groups.setdefault(BR.sha(p), (p, []))[1].append((i, v, k, t))
        self.stop = threading.Event()

    @staticmethod
    def _rows(f):
        if not f.exists():
            return
        for line in open(f):
            try:
                yield json.loads(line)
            except json.JSONDecodeError:
                continue

    def rebuild(self):
        """Missing calls in breadth-first order, minus the calls already in flight here."""
        B.SUBJECT = self.subject
        have = B.done_counts()
        todo = []
        with self.lock:
            # calls the Deferred runner has open count as held (2026-12-03 18:3x: both now work from the queue front)
            deferred = Counter() if AISTUDIO else B.deferred_open(self.subject)
            for order, (s, (p, cs)) in enumerate(self.groups.items()):
                if AISTUDIO and s in BLOCKED:
                    continue
                held = sum(min(BR.REPS, have.get((s, *c), 0)) for c in cs) + self.inflight[s] + deferred[s]
                todo += [(x // len(cs), order, s) for x in range(held, BR.REPS * len(cs))]
            todo.sort()
            self.queue = [s for (_, _, s) in todo]
        return len(todo)

    def take(self):
        with self.lock:
            if not self.queue:
                return None
            s = self.queue.pop(0)
            self.inflight[s] += 1
            return s

    def done(self, s):
        with self.lock:
            self.inflight[s] -= 1

    def write(self, s, rec):
        """Give the answer the next free answer number of a cell with this prompt; drop it if all are full."""
        B.SUBJECT = self.subject
        with B.results_lock():
            have = B.done_counts()
            for (i, v, k, t) in self.groups[s][1]:
                rep = have.get((s, i, v, k, t), 0)
                if rep < BR.REPS:
                    break
            else:
                return False
            with open(B.ONLINE, "a") as fh:
                fh.write(json.dumps({"subject": self.subject, "item": i, "version": v, "kind": k, "task": t, "rep": rep,
                                     "prompt_sha": s, "params": B.GEN, "ts": time.strftime("%Y-%m-%dT%H:%M:%S"), **rec},
                                    ensure_ascii=False) + "\n")
        return True

    def worker(self):
        import httpx
        # env GEMINI_ONLINE_LOC (2026-12-03 ~18:30 Beijing, user: "我允许贵的调用方式来提高成功率…能用赠金就行"): a
        # probe on the second trial account got 5 of 6 direct calls through on the eu multi-region and 0 of 12 on
        # global and us (Priority on global: 0 of 6). Multi-region prices are about 10% above global.
        loc = "aistudio" if AISTUDIO else os.environ.get("GEMINI_ONLINE_LOC", "global")
        if AISTUDIO:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.subject}:generateContent"
            hdr = {"x-goog-api-key": self.env["GEMINI_API_KEY"], "Content-Type": "application/json"}
        else:
            url = (f"{B.api_base(loc)}/v1/projects/{B.env_project(self.env)}/locations/{loc}/"
                   f"publishers/google/models/{self.subject}:generateContent")
        back = 2.0
        while not self.stop.is_set():
            s = self.take()
            if s is None:
                time.sleep(30)
                continue
            body = {"contents": [{"role": "user", "parts": [{"text": self.groups[s][0]}]}], "generationConfig": B.GEN}
            t0 = time.time()
            try:
                r = httpx.post(url, headers=hdr if AISTUDIO else B.hdr(self.env), json=body, timeout=900)
            except Exception:  # noqa: BLE001 - transport; try again later
                self.done(s)
                self.stats["transport"] += 1
                time.sleep(back)
                continue
            self.done(s)
            if r.status_code == 200:
                back = 2.0
                rec = BR._gemini_parse(r.json(), t0, BACKEND)
                rec["location"] = loc
                c = cost(self.subject, rec["usage"]) * (1.1 if loc not in ("global", "aistudio") else 1)
                with self.lock:
                    self.spent += c
                    self.stats["ok"] += 1
                if self.write(s, rec):
                    self.stats["written"] += 1
                else:
                    self.stats["dropped (cell full)"] += 1
                if self.spent >= self.budget:
                    print(f"budget reached: ${self.spent:.2f}", flush=True)
                    self.stop.set()
                continue
            self.stats[f"http {r.status_code}"] += 1
            if r.status_code == 401 and not AISTUDIO:
                BR.trial_token(force=True)
            elif r.status_code not in (429, 500, 502, 503, 504):
                print("giving up on a call:", r.status_code, r.text[:200], flush=True)
                continue
            with self.lock:  # rejected: put the call back at the front, then wait
                self.queue.insert(0, s)
            time.sleep(back * (0.5 + random.random()))
            back = min(120.0, back * 2)

    def run(self):
        left = self.rebuild()
        print(f"{time.strftime('%H:%M')} {self.subject}: {left} calls missing, spent so far ${self.spent:.2f}, "
              f"budget ${self.budget:.0f}, {self.workers} workers", flush=True)
        threads = [threading.Thread(target=self.worker, daemon=True) for _ in range(self.workers)]
        for th in threads:
            th.start()
        t_last, ok_last = time.time(), 0
        while not self.stop.is_set():
            self.stop.wait(300)
            left = self.rebuild()  # picks up answers the batch cycle collected meanwhile
            dt = (time.time() - t_last) / 3600
            print(f"{time.strftime('%H:%M')} {dict(self.stats)} | {(self.stats['ok'] - ok_last) / dt:.0f} answers/h | "
                  f"spent ${self.spent:.2f} | {left} missing", flush=True)
            t_last, ok_last = time.time(), self.stats["ok"]
            if left == 0 and not sum(self.inflight.values()):
                print("every cell has its answers", flush=True)
                self.stop.set()
        return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--subject", default="gemini-4-carbon")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--budget", type=float, default=120.0, help="stop when this run's estimated spend reaches it ($)")
    a = ap.parse_args()
    return Runner(load_env(), a.subject, a.workers, a.budget).run()


if __name__ == "__main__":
    raise SystemExit(main())
