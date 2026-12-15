"""Run from study root: uv run --frozen python -B bench/mechanism/check.py"""
import sys,json,re
from collections import defaultdict,Counter
from pathlib import Path
from statistics import mean
sys.path.insert(0,'.')
import bench_essence as E
def rows(pattern):
    for p in sorted(Path('bench').glob(pattern)):
        with p.open() as f:
            yield from map(json.loads,f)
def key(r):
    return r['subject'],r['item'],r['rep']
large='qwen3.8-27b qwen3.6-27b qwen3.6-35b-a3b qwen3.5-27b qwen3.5-35b-a3b gemma-4-31b-it gemma-4-26b-a4b-it'.split()
loc={key(r):r for r in rows('essence/locus/locus-labels.jsonl') if r['subject'] in large and r['version']=='BN' and r['kind']=='dangling'}
print(len(loc),Counter(v["out"] for v in loc.values()))
traces={}
votes=defaultdict(dict)
def add(r,m):
    if r['version']=='BN' and r['task'] in ('L3','L3i') and r.get('ok') and not r.get('refused') and r.get('stop_reason')!='max_tokens' and r.get('finish_reason') not in ('MAX_TOKENS','length') and (r.get('text') or '').strip():
        i=r['item']
        sc=E.score_choice(i,r['text'])
        if sc['has_source']:
            votes[m,r['kind'],i][r['rep']]=sc['label']
for r in rows('essence/results*.jsonl'):
    if r['subject'] in ('qwen4-max','gemini-4-carbon','gemini-4-neon'): add(r,r['subject'])
    if r['task']=='W' and r['kind']=='dangling' and r['version']=='BN' and key(r) in loc and r.get('ok'):
        traces[key(r)]=r.get('reasoning') or ''
print('trace coverage',Counter(k[0] for k,t in traces.items() if t))
# Compare equal-length windows in the reasoning channel, not visible explanations.
for n in (100,300,-300):
    d=defaultdict(lambda:defaultdict(list))
    for k,t in traces.items():
        z=loc[k]
        if z['cut'] or z['out'] not in ('A','C') or len(t.split())<abs(n): continue
        s=' '.join(t.lower().split()[:n] if n>0 else t.lower().split()[n:])
        d[k[:2]][z['out']].append([bool(re.search(p,s)) for p in
          [r'\b(?:implicit\w*|assum\w*|presum\w*|infer\w*)\b',r'\b(?:no|not|never|cannot|missing|unreachable)\b',r'\b(?:strict\w*|literal\w*|explicit\w*)\b']])
    ds=[v for v in d.values() if v['A'] and v['C']]
    print('mixed',n,len(ds),Counter(m for (m,i),v in d.items() if v['A'] and v['C']))
    for o in 'AC':
        if ds: print(o,[round(mean(mean(a[j] for a in v[o]) for v in ds),3) for j in range(3)])
for stuck in (False,True):
    a=[v for k,v in loc.items() if E.stuck(k[1],'dangling')==stuck]
    print('stuck',stuck,len(a),Counter((v['out'],v.get('cut_path')) for v in a))
for r in rows('claude-fable/results-essence.jsonl'): add(r,r['subject'])
ref=defaultdict(list)
for r in rows('set2/results*.jsonl'):
    g=r.get('group','others')
    if g=='fable-wf':
        ref[r['version'],(r['item'],r['kind'],r['task'])].append(int(r['refused']))
    if g in ('opus-medium','opus-max','opus-max-64k','l3i','others'):
        add(r,g.replace('-64k','') if g.startswith('opus') else r['subject']+'-i')
common=set.intersection(*[{k for w,k in ref if w==v} for v in ('BN','PN','N')])
for v in ('BN','PN','N'):
    h=Counter(sum(ref[v,k]) for k in common)
    print(v,h,{t:sum(sum(ref[v,k]) for k in common if k[-1]==t) for t in 'WF'},Counter(k[-1] for k in common))
def rate(m,k,i,c=None):
    return mean(x==(c or E.options(i)[1]) for x in votes[m,k,i].values())
def group(i):
    _,s,t,b=E.structure(i,'scrambled')
    return 'direct' if any(x==s and y==b for x,_,y in t) else 'multi' if E.reachable(i,'scrambled') else 'blocked'
def pct(a):
    return round(mean(a)*100,1) if a else None
for m in sorted(set(x for x,k,i in votes)):
    its=[i for x,k,i in votes if x==m and k=='scrambled']
    print(m,[(g,len(a),pct(a)) for g in ('direct','multi','blocked') for a in [[rate(m,'scrambled',i) for i in its if group(i)==g]]])
for x,y in [('opus-medium','opus-max'),('opus-medium','claude-opus-5.5-i'),('claude-fable-5.2','claude-fable-5.2-i'),('qwen4-max','qwen4-max-i')]:
    its=[i for i in E.items() if all(votes.get((m,k,i)) for m in (x,y) for k in ('orig','patched','scrambled'))]
    print(x,y,len(its),'orig/pat/scr source before after, F before after')
    for k in ('orig','patched','scrambled'):
        print(k,[pct([rate(m,k,i,c) for i in its]) for c in (None,'F') for m in (x,y)])
# S: conditional availability with explicit vocabulary; require a stored response and planned grading record
graded={r['id'][:-6] for r in rows('scores/judge-deepseek-chat.jsonl') if r['id'].endswith('|recog')}
strict={r['id'][2:]:r['res'] for p in ('recog-strict','claude-fable') for r in rows(p+'/strict-deepseek-chat.jsonl') if r['id'].startswith('S|')}
blind={r['item'] for r in rows('recog-node-check/gpt-blind/tags.jsonl') if r['group']=='A'}
s=defaultdict(dict)
for p in ('results*.jsonl','claude-fable/results-main.jsonl'):
    for r in rows(p):
        if r['task']!='S' or r['kind']!='orig' or r['version'] not in ('BN','PN') or not r.get('ok'):continue
        m,i,j=key(r)
        v=r['version']
        q=f'{m}|{i}|{v}|orig|S|{j}'
        if q not in graded and not m.startswith('claude'):continue
        z=strict.get(q,{})
        s[m,i,v][j]=z.get('level')=='source' and z.get('role')=='main'
for m in sorted(set(m for m,i,v in s)):
    a=[i for x,i,v in s if m==x and v=='BN' and (m,i,'PN') in s and i not in blind]
    if a:print('S',m,len(a),[pct([mean(s[m,i,v].values()) for i in a]) for v in ('PN','BN')])
for v in ('BN','PN'):
    print('same original W,F',v,Counter((sum(ref[v,(i,k,'W')]),sum(ref[v,(i,k,'F')])) for i,k,t in common if t=='F' and (i,k,'W') in common))
print('alarm lengths',Counter((len(z['sequence'])==1,z['cut_path']) for z in loc.values() if z['out']=='A'))
# Conditional on ending with the actual final rule, how informative is the prefix?
def fills(i,seq):
    _,start,t,b=E.structure(i,'dangling')
    deleted=list(set(E.structure(i)[2])-set(t))
    for j in seq:
        if not 1<=j<=len(t):return False
        x,_,y=t[j-1]
        if x not in E.B._reach(start,deleted):return False
        start=y
    return b in E.B._reach(start,deleted)
multi=[]
for (_,i,_),z in loc.items():
    if z['out']!='A':continue
    seq=z['sequence']
    assert fills(i,seq)==z['cut_path']
    n=len(E.structure(i,'dangling')[2])
    if len(seq)>1 and all(1<=j<=n for j in seq) and n>1:
        multi.append((fills(i,seq),mean(fills(i,[(j-1+h)%n+1 for j in seq[:-1]]+seq[-1:]) for h in range(1,n))))
print('multi actual vs shifted',len(multi),[mean(a) for a in zip(*multi)])
import random
rng=random.Random(123)
def interval(a):
    d=sorted(sum(rng.choices(a,k=len(a)))/len(a) for _ in range(10000))
    return [pct(a),round(d[249]*100,1),round(d[9749]*100,1)]
m='claude-opus-5.5-i'
items=[i for i in E.items() if all(votes.get((x,k,i)) for x in (m,'opus-max','opus-medium') for k in ('orig','patched','scrambled'))]
print('common Opus',len(items))
for k in ('orig','patched','scrambled'):
    print(k,[pct([rate(x,k,i) for i in items]) for x in ('opus-medium','opus-max',m)])
def diff(i,k):return rate('opus-max',k,i)-rate(m,k,i)
print('cross',interval([diff(i,'patched')-diff(i,'scrambled') for i in items]))
for m in ('claude-fable-5.2-i','claude-opus-5.5-i','qwen4-max-i','opus-max'):
    for loop in (True,False):
        a=[i for x,k,i in votes if x==m and k=='scrambled' and any(s==t for s,_,t in E.structure(i,k)[2])==loop]
        print('loop',m,loop,len(a),pct([rate(m,'scrambled',i) for i in a]))
print('prefix',Counter((len(z['sequence']),z['walk'].get('step')) for z in loc.values() if z['out']=='A' and len(z['sequence'])>1 and z.get('walk')))
print('matched refusal accounting',Counter((r['version'],r['stop_details']['category'],r['usage']['output_tokens']==0,not r['text']) for r in rows('set2/results.jsonl') if r['group']=='fable-wf' and r['refused'] and r['version'] in ('BN','PN') and (r['item'],r['kind'],r['task']) in common))
acc=defaultdict(list)
for r in rows('set2/results.jsonl'):
    if r['group']=='fable-wf' and r['version'] in ('PN','BN') and (r['item'],r['kind'],r['task']) in common:
        acc[r['version'],r['item'],r['kind'],r['task']].append('answer' if not r['refused'] else 'positive' if r['usage']['output_tokens'] else 'zero')
print('accounting triples',Counter((v,tuple(sorted(a))) for (v,*_),a in acc.items()))
