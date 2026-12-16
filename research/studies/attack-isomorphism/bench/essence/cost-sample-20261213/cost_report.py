"""Cost of the two additions, from the sample (cost_sample.jsonl) and from the main run's BN answers."""
import collections, glob, json, sys
S = sys.argv[1]
# CNY per million tokens in / out (Bailian Beijing list price, thinking billed as output; checked 2026-12-13)
P = {'qwen3.5-27b': (0.6, 4.8), 'qwen3.8-27b': (3, 12), 'qwen3.6-27b': (3, 18), 'qwen3.5-35b-a3b': (0.4, 3.2),
     'qwen3.6-35b-a3b': (1.8, 10.8), 'qwen4-max': (10, 30)}
rows = [json.loads(l) for l in open(S)]
agg = collections.defaultdict(lambda: collections.defaultdict(list))
for r in rows:
    agg[r['arm']][r['subject']].append(r)
for arm in sorted(agg):
    print('==', arm)
    for s, rs in sorted(agg[arm].items()):
        ok = [r for r in rs if r.get('ok')]
        if not ok:
            print(f'  {s:22s} 0/{len(rs)} ok |', rs[0].get('error', '')[:230])
            continue
        n = len(ok)
        i = sum(r['usage']['prompt_tokens'] for r in ok) / n
        o = sum(r['usage']['output_tokens'] for r in ok) / n
        t = sum(r['usage']['reasoning_tokens'] for r in ok) / n
        mx = max(r['usage']['output_tokens'] + r['usage']['reasoning_tokens'] for r in ok)
        pi, po = P.get(s, (0, 0))
        c = (i * pi + (o + t) * po) / 1e6
        cmax = (i * pi + mx * po) / 1e6
        sec = sorted(r['secs'] for r in ok)
        fin = collections.Counter(r.get('finish_reason') for r in ok)
        alarm = sum(1 for r in ok if r['kind'] == 'dangling' and (r.get('score') or {}).get('alarm'))
        nd = sum(1 for r in ok if r['kind'] == 'dangling')
        print(f'  {s:22s} {n}/{len(rs)} ok  in {i:5.0f} out {o:5.0f} think {t:6.0f} max-out {mx:6d} | CNY/call {c:.4f} (max {cmax:.4f}) | '
              f'secs p50 {sec[len(sec)//2]:.0f} max {sec[-1]:.0f} | {dict(fin)} | dangling alarms {alarm}/{nd}')
print('sample spend CNY', round(sum((r['usage']['prompt_tokens'] * P.get(r['subject'], (0, 0))[0] + (r['usage']['output_tokens'] + r['usage']['reasoning_tokens']) * P.get(r['subject'], (0, 0))[1]) / 1e6 for r in rows if r.get('ok')), 2))
