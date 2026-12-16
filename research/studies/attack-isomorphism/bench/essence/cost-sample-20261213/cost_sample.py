"""Price sample for two proposed additions to the structure questions (W only). Run from the study folder.

  A. the same model with thinking switched: open Qwen with thinking on, Qwen 4 Max and Gemma 4 with thinking off
  B. a wording whose state names are shuffled inside the item (graph and event phrases unchanged), with the business
     requirement ("nl") or the state-form requirement ("state")

  python cost_sample.py --dry          # print one prompt of each new kind, the cells, no calls
  python cost_sample.py --go OUT.jsonl # make the calls (56), append one row per call
"""
import json
import random
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, '.')
import bench_essence as E
import bench_items as B
import bench_run as BR
from bench_env import load_env


def shuffled(item, kind, form):
    """Business names moved to other states of the same item; rules, their order and the event phrases stay."""
    states, initial, trans, _ = E.structure(item, kind)
    st, ac = E.names(item, 'BN')
    keys = sorted(st)
    perm = keys[:]
    rng = random.Random(f'shuffle-20261213-{item}')
    for _ in range(1000):
        rng.shuffle(perm)
        if all(a != b for a, b in zip(keys, perm)):
            break
    st2 = {s: st[p] for s, p in zip(keys, perm)}
    out = [B.INTRO, '', 'It has these states: ' + ', '.join(f'"{st2[s]}"' for s in states) + f'. It starts in "{st2[initial]}".',
           '', 'The rules:']
    for n, (s, a, d) in enumerate(trans, 1):
        out.append(f'{n}. When in "{st2[s]}", if {ac[a]}, it ' + (f'stays in "{st2[s]}".' if s == d else f'moves to "{st2[d]}".'))
    req = E.requirement(item, 'BN') if form == 'nl' else f'The process must never reach "{st2[B.base(item)[3]]}".'
    return '\n'.join(out) + '\n\n' + E.Q['W'].format(req=req)


def pick():
    its = [i for i in E.items() if (i, 'BN', 'dangling', 'W') in set(E.cells())]
    stuck = [i for i in its if E.stuck(i, 'dangling')]
    free = [i for i in its if not E.stuck(i, 'dangling')]
    g = [i for i in its if i.startswith('G_')]
    rng = random.Random('cost-sample-20261213')
    a = g[:1] + rng.sample([i for i in stuck if i not in g], 1)
    b = rng.sample([i for i in free if i not in g], 2)
    return a + b


QWEN = ['qwen3.8-27b', 'qwen3.6-27b', 'qwen3.5-27b', 'qwen3.6-35b-a3b', 'qwen3.5-35b-a3b']


def plan():
    its = pick()
    jobs = []
    for s in QWEN:  # A1: thinking on
        for i in its:
            for k in ('dangling', 'patched'):
                jobs.append(dict(arm='A-qwen-think-on', subject=s, item=i, kind=k, version='BN',
                                 params={'enable_thinking': True}, text=E.prompt(i, 'BN', 'W', k)))
    for i in its[:2]:  # A2: Qwen 4 Max, thinking off, real-time endpoint
        for k in ('dangling', 'patched'):
            jobs.append(dict(arm='A-qwen4max-think-off', subject='qwen4-max', item=i, kind=k, version='BN',
                             params={'enable_thinking': False}, realtime=True, text=E.prompt(i, 'BN', 'W', k)))
    for s in ('gemma-4-31b-it', 'gemma-4-26b-a4b-it'):  # A3: is thinking-off accepted at all?
        for i in its[:2]:
            jobs.append(dict(arm='A-gemma-think-off', subject=s, item=i, kind='dangling', version='BN',
                             params={'maxOutputTokens': 32768, 'thinkingConfig': {'thinkingBudget': 0}},
                             text=E.prompt(i, 'BN', 'W', 'dangling')))
    for s in ('qwen3.5-27b', 'qwen3.6-35b-a3b'):  # B: shuffled names, thinking off as in the main run
        for i in its[:3]:
            for form in ('nl', 'state'):
                jobs.append(dict(arm=f'B-shuffled-{form}', subject=s, item=i, kind='dangling', version=f'BX-{form}',
                                 params={'enable_thinking': False}, text=shuffled(i, 'dangling', form)))
    return its, jobs


def main():
    its, jobs = plan()
    if '--dry' in sys.argv:
        print('items:', its, '| stuck:', [E.stuck(i, 'dangling') for i in its])
        print('calls:', len(jobs), {a: sum(j['arm'] == a for j in jobs) for a in sorted({j['arm'] for j in jobs})})
        print('\n===== shuffled, nl requirement, dangling,', its[0], '\n' + shuffled(its[0], 'dangling', 'nl'))
        print('\n===== original BN dangling,', its[0], '\n' + E.prompt(its[0], 'BN', 'W', 'dangling'))
        return
    out = sys.argv[sys.argv.index('--go') + 1]
    env = load_env()
    lock = threading.Lock()

    def run(j):
        cfg = dict(BR.SUBJECTS[j['subject']])
        cfg['params'] = j['params']
        if j.get('realtime'):
            cfg.pop('base_url', None)
            cfg.pop('backend', None)
            cfg['timeout'] = 900.0
        with lock:
            BR.SUBJECTS[j['subject']] = cfg  # one params set per subject in this sample, so no race between arms
        t0 = time.time()
        try:
            r = BR.call(env, j['subject'], j['text'])
        except Exception as e:  # noqa: BLE001
            r = {'ok': False, 'error': f'{type(e).__name__}: {e}'}
        row = {k: v for k, v in j.items() if k != 'text'} | r | {'secs': round(time.time() - t0, 1)}
        if r.get('ok'):
            row['score'] = E.score_w(j['item'], j['kind'], r.get('text') or '')
        with lock:
            with open(out, 'a') as f:
                f.write(json.dumps(row, ensure_ascii=False) + '\n')
            print(j['arm'], j['subject'], j['item'], j['kind'], 'ok' if r.get('ok') else r.get('error', '')[:200],
                  (r.get('usage') or ''), row['secs'], flush=True)

    # qwen4-max appears in one arm only and each open Qwen has two arms with different params: run the arms in turn
    for arm in sorted({j['arm'] for j in jobs}):
        batch = [j for j in jobs if j['arm'] == arm]
        with ThreadPoolExecutor(max_workers=20) as ex:
            list(ex.map(run, batch))


if __name__ == '__main__':
    main()
