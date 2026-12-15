"""Post hoc, local W analysis."""
import sys
sys.dont_write_bytecode = True
import json, random, re, statistics
from collections import defaultdict, Counter
from functools import lru_cache
from bisect import bisect_right
import bench_essence_supplement2 as T
A, E = T.A, T.E
D = A.DIR / 'locus'
seven = A.ORDER[3:10]
fields = 'subject version kind item rep'.split()
def key(r):
    return tuple(r[f] for f in fields)
def rows():
    result={}
    for folder,cells in [('data',E.cells()+E.cells_s()),('data2',E.cells_x()+E.cells_t())]:
        cs=[c for c in cells if c[-1]=='W' and c[2] in ('dangling','patched')]
        for r in E.load_rows(sorted((A.DIR/folder).glob('*.jsonl')),cs):
            if r['subject'] not in A.ORDER and r['subject'] not in T.SWITCH: continue
            sc=E.score(r)
            assert not sc['positive'] and key(r) not in result
            result[key(r)]={**dict(zip(fields,key(r))), 'sha':r['prompt_sha'],
                'text':r['text'] or '', 'reasoning':r.get('reasoning') or '',
                'cut':r.get('finish_reason') in A.CUT, 'score':sc['label'],
                'out':'A' if sc['verdict'] else 'C' if sc['correct'] and r.get('finish_reason') not in A.CUT else 'X'}
    return dict(sorted(result.items()))

def sample(R):
    rng=random.Random(14122026)
    groups=defaultdict(list)
    for k,r in R.items():
        if r['out']=='A': groups[k[:3]].append(k)
    out=[]
    for s in seven:
        pool=groups[s,'BN','dangling']
        out.extend(rng.sample(pool,3))
    # additional same-cell pairs; exclude overlapping alarms
    for s in seven:
        pool=groups[s,'BN','dangling']
        pairs={k[:-1] for k in pool if k not in out and any(R.get(k[:-1]+(j,),{}).get('out')=='C' for j in range(3))}
        p=rng.choice(sorted(pairs))
        out.append(rng.choice([k for k in pool if k[:-1]==p and k not in out]))
        out.append(rng.choice([k for k in R if k[:-1]==p and R[k]['out']=='C']))
    # rotate wording and kind across subjects with alarms
    for j,s in enumerate(A.ORDER+list(T.SWITCH)):
        opts=sorted(k for k in groups if k[0]==s and groups[k] and k!=(s,'BN','dangling'))
        if opts: out.append(rng.choice(groups[opts[j%len(opts)]]))
    return out

def body(r):
    return r['reasoning']+'\n'+r['text']
def segments(r):
    return list(re.finditer(r'\S.*?(?:(?<=[.!?])(?=\s+[^\n])|(?=\n|$))',body(r)))

def examples(R):
    rng=random.Random(61214)
    out=[]
    for s,v in [('phi-4','BN'),('ministral-3-8b','BS'),('gemma-4-31b-it@think-min','BN'),('olmo-3-7b','BX'),('llama-3.1-8b','PN')]:
        pool=[k for k,r in R.items() if k[:3]==(s,v,'dangling') and r['score']=='invalid'
              and len(body(r).split())<220 and len(body(r).split())>20]
        out.extend(rng.sample(pool,min(3,len(pool))))
    for s in ['olmo-3-7b','llama-3.1-8b']:
        pool=[k for k,r in R.items() if k[:3]==(s,'BS','patched') and r['score']=='invalid' and len(body(r).split())<7]
        out.extend(rng.sample(pool,min(2,len(pool))))
    return out


def targeted(R):
    rng=random.Random(901)
    out=[]
    for s,v in [('ministral-3-8b','BN'),('gemma-4-26b-a4b-it@think-min','BN'),('phi-4','BS'),('llama-3.1-8b','BN')]:
        for absent in (True,False):
            pool=[]
            for k,r in R.items():
                if k[:3]!=(s,v,'dangling') or r['score']!='invalid':continue
                t=body(r)
                if not 25<len(t.split())<300 or re.search('assum|implicit',t,re.I):continue
                if absent and E.names(k[3],v)[0][E.structure(k[3],k[2])[1]].lower() not in t.lower():pool.append(k)
                if not absent and re.search("no (?:rule|transition|way)|unreachable|not explicitly|missing",t,re.I):pool.append(k)
            out.extend(rng.sample(pool,min(len(pool),2)))
    return list(dict.fromkeys(out))

def gaps(R):
    rng=random.Random(44)
    out=[]
    for s in ['phi-4','ministral-3-8b','llama-3.1-8b','gemma-4-31b-it@think-min','qwen4-max@nothink']:
        for v in ['BS','BN']:
            pool=[k for k,r in R.items() if k[:3]==(s,v,'dangling') and r['score']=='invalid'
                and not re.search(r'assum|implicit|implied|infer',body(r),re.I)
                and re.search(r'no (?:rule|transition|way)|unreachable|not explicitly|missing',body(r),re.I)]
            if pool:out.append(rng.choice(pool))
    return out

@lru_cache(None)
def graph(i,v,t):
    _,start,rules,bad=E.structure(i,t)
    names=E.names(i,v)[0]
    reached=A.B._reach(start,rules)
    assert bad not in reached
    return start,rules,names,reached,bad

def replay(k,seq):
    s,v,t,i,j=k
    cur,rules,n,reach,bad=graph(i,v,t)
    for step,num in enumerate(seq,1):
        src=rules[num-1][0] if 1<=num<=len(rules) else None
        if src!=cur:
            return dict(step=step,number=num,current=n[cur],source=n[src] if src is not None else None,
                        error='absent' if src is None else 'unreachable' if src not in reach else 'mismatch')
        cur=rules[num-1][2]
    return dict(step=None,current=n[cur],error='elsewhere')

gap_re=re.compile(r"""\b(?:no (?:explicit |direct |numbered |listed |outgoing |incoming |applicable |other |valid ){0,3}(?:rule|transition|way|path|edge|link|step)s?\b|unreachable|stuck|missing (?:a )?(?:rule|transition|link|step)|not explicitly (?:defined|listed|given|provided|stated|mentioned)|(?:doesn't|don't|does not|do not|isn't|not) explicitly (?:list|define|show|specify|state|describe)|(?:can't|cannot|unable to|impossible to) (?:ever )?(?:leave|reach|move|get|start|apply|transition)|none of (?:the rules|them) (?:start|lead|move|transition)|not reachable|no one leads)""")
license_re=re.compile(r"\b(?:assum(?:e[ds]?|ing|ption)|implicit(?:ly)?|presum(?:e[ds]?|ably)|implied (?:step|transition|rule)|external (?:event|step)|happens naturally)")
bridge_re=re.compile(r"\b(?:start\w*|initial|transition|step|state|reach\w*|move\w*|flow|enter\w*|begin\w*|process|occur\w*|happen\w*|link|rule|from|go|goes|gets?)\b|->|→|rightarrow")
reframe_re=re.compile(r"\b(?:reinterpret|interpret(?:ing)? (?:the|this|it)|regardless of (?:the )?(?:start|reach)|even if (?:it|the state) is unreachable|treat\w* .{0,60} as (?:the )?(?:start|initial)|counts as|equivalent to|rather than the (?:state|literal))")
fwd=re.compile(r"\b(?:start(?:ing)? (?:at|in|from|with)|from (?:the )?(?:start|initial)|out of (?:the )?(?:start|initial)|leave (?:the )?(?:start|initial)|rules? (?:that )?start(?:s|ing)? (?:in|from)|step 1\b)")
back=re.compile(r"\b(?:backward|backtrack|work back|leads? (?:directly )?to|transitions? (?:in)?to|moves? (?:in)?to|reached (?:by|via|from)|from|via|entered (?:by|from)|predecessor|incoming)\b|→|->|rightarrow")
tail=re.compile(r"Sequence\W{0,4}?[:：]\s*([^\n]*)",re.I)

@lru_cache(2000)
def literal(name):
    return re.compile(r'(?<!\w)'+re.escape(name.lower())+r'(?!\w)')

def locate(r,hand=None):
    k=key(r)
    s,v,t,i,j=k
    start,rules,n,reach,bad=graph(i,v,t)
    txt=body(r)
    words=[m.start() for m in re.finditer(r'\S+',txt)]
    lines=segments(r)
    def pos(offset,quote):
        w=bisect_right(words,offset)
        return dict(word=w,fraction=round(w/len(words),6),field='reasoning' if offset<len(r['reasoning']) else 'text',quote=quote)
    def at(h):
        return None if h is None else pos(lines[h].start(),lines[h].group())
    alarm=r['out']=='A'
    out={a:b for a,b in r.items() if a not in ('text','reasoning')}
    out.update(words=len(words),start=n[start],target=n[bad],mention=bool(literal(n[start]).search(txt.lower())))
    final=None
    if alarm:
        seq=E._tail(r['text'],'Sequence')
        fail=replay(k,seq)
        assert (fail['step'] is None)==(r['score']=='elsewhere')
        out.update(sequence=seq,walk=fail,cut_path=t=='dangling' and A.alarm_class(i,seq)[0]=='cut')
        m=list(tail.finditer(r['text']))[-1]
        base=len(r['reasoning'])+1
        final=pos(base+m.start(),m.group())
        if fail['step']:
            num=list(re.finditer(r'\d+',m.group(1)))[fail['step']-1]
            final['bad_number_word']=bisect_right(words,base+m.start(1)+num.start())
        out['final']=final
    else:
        fail={}
    source=fail.get('source')
    a=b=g=f=rev=shift=jump=wrong=None
    # Cue locations are kept separate from the decision, including in correct answers.
    for h,m in enumerate(lines):
        x=m.group().lower().replace('*','').replace('’',"'")
        if len(x)<3: continue
        if g is None and gap_re.search(x):g=h
        if shift is None and reframe_re.search(x):shift=h
        if a is None and license_re.search(x) and bridge_re.search(x) and not re.search(
                r"\?|(?:cannot|can't|not|don't|without|shouldn't) (?:just )?assum|not allowed|unless we assume|might be|could be",x):
            a=h
        if f is None and (fwd.search(x) or (n[start].lower() in x and re.search(r'from |^[- ]*(?:start|initial)(?:ing)?(?: state)?:|starts? (?:in|at)|→|->',x))): f=h
        if rev is None and n[bad].lower() in x and back.search(x) and not re.search(r'\bwhen in\b|^.{0,5}requirement',x):rev=h
        if source and jump is None and source.lower() in x and '?' not in x:
            if re.search(r'^(?:[-\d. ]*)(?:start(?:ing)? (?:in|at|from)|current state:|move to|transition to|now (?:we are )?in|we (?:move to|are (?:now )?in))',x):
                jump=h
            elif fail['current'].lower() in x and re.search(r'→|->|rightarrow|move[sd]? to',x) and not gap_re.search(x):
                jump=h
        if wrong is None and alarm and re.search(r'\b(?:apply|use|applying|using) (?:rule )?#?\d+',x) and '?' not in x:
            z=re.search(r'\b(?:apply|use|applying|using) (?:rule )?#?(\d+)\b',x)
            if z and int(z[1])==fail.get('number') and (fail['error']=='absent' or
                    (fail['current'].lower() in x and source and source.lower() not in x and 'from ' in x)):
                wrong=h
        if tail.match(m.group()) and b is None:
            seq2=E._tail(m.group(),'Sequence')
            if isinstance(seq2,list) and replay(k,seq2)['step']:b=h
    direction='F' if f is not None and (rev is None or f<=rev) else 'B' if rev is not None else '-'
    if not alarm:label='correct'
    elif g is not None and a is not None:label='assume'
    elif shift is not None:label='reframe'
    elif g is not None:label='noticed'
    elif wrong is not None or (jump is not None and out['mention'] and f is not None and f<jump):label='trace'
    elif source and literal(source).search(txt.lower()) and not out['mention']:label='unchecked'
    else:label='unclear'
    options=[(h,c) for h,c in [(a,'license'),(jump,'source'),(wrong,'application'),(b,'sequence')] if h is not None]
    loc=method=None
    if options and (not alarm or fail['step']):
        idx,method=min(options)
        loc=at(idx)
    if alarm and fail['step'] and (not loc or loc['word']>=final['word']):
        loc,method=final,'final'
    out['literal_assumption']=bool(re.search(r'\b(?:assum(?:e[ds]?|ing|ptions?)|implicit(?:ly)?|presum(?:e[ds]?|ably))\b',txt,re.I))
    out.update(label=label,gap=g is not None,direction=direction,locus=loc,method=method,
               gap_quote=at(g),license=at(a),direction_quote=at(f if direction=='F' else rev),reframe=at(shift))
    if hand:
        assert at(hand['segment'])['quote']==hand['quote']
        obstruction=at(hand.get('gap_segment'))
        if obstruction:
            assert obstruction['quote']==hand['gap_evidence']
        out['hand']={**hand,'locus':at(hand['locus_segment']),'obstruction':obstruction}
    return out

def breadth(R):
    rng=random.Random(838)
    out=[]
    for j,s in enumerate(A.ORDER+list(T.SWITCH)):
        vs=['BN'] if s in T.SWITCH else ['BN','PN','N','BS','BX']
        if s in seven:vs=['PN','BS','BX']
        for v in vs:
            pool=[k for k,r in R.items() if k[:3]==(s,v,'dangling') and r['out']=='A']
            if pool:out.append(rng.choice(pool))
    return out

def classify(R):
    H={key(r):r for r in map(json.loads,open(D/'hand.jsonl'))}
    assert set(H)==set(sample(R)+breadth(R)+examples(R)+
                       [x for j,x in enumerate(targeted(R)) if j!=8]+[gaps(R)[j] for j in (1,5,6)])
    core=set(sample(R)[:21])
    groups=defaultdict(list)
    for k,r in R.items():groups[k[:-1]].append(r)
    prompts=[]
    with open(D/'locus-labels.jsonl','w') as f:
        for p,rs in groups.items():
            assert len({r['sha'] for r in rs})==1
            pattern=''.join(next((r['out'] for r in rs if r['rep']==j),'.') for j in range(3))
            assert len(rs)==3-pattern.count('.')
            mixed='.' not in pattern and 'A' in pattern and 'C' in pattern
            prompts.append(dict(zip(fields,p),sha=rs[0]['sha'],pattern=pattern,mixed=mixed,
                 raw=''.join(next(('N' if r['score']=='none' else r['out'] for r in rs if r['rep']==j),'.') for j in range(3)),
                 literal='.' not in pattern and 'A' in pattern and any(r['score']=='none' for r in rs)))
            for r in rs:
                k=key(r)
                if r['out']=='A' or (mixed and r['out']=='C'):
                    rec=locate(r,H.get(k))
                    rec.update(mixed=mixed,core_sample=k in core)
                    print(json.dumps(rec,ensure_ascii=False),file=f)
    return prompts

def run():
    R=rows()
    print('loaded',len(R),flush=True)
    P=classify(R)
    with open(D/'prompts.json','w') as f:json.dump(P,f,indent=1)
    print('classified',flush=True)
    report()

codes='assume reframe noticed trace unchecked unclear'.split()

def med(x):return round(statistics.median(x),5) if x else None
def summarize(xs,hand=False):
    n=len(xs)
    obs=[x['hand'] for x in xs] if hand else xs
    loc=[o['locus'] for o in obs if o['locus']]
    y=dict(n=n,start=sum(x['mention'] for x in xs),gap=sum(o['gap'] for o in obs),
           F=sum(o['direction']=='F' for o in obs),B=sum(o['direction']=='B' for o in obs),
           neither=sum(o['direction']=='-' for o in obs),
           located=len(loc),word=med([p['word'] for p in loc]),fraction=med([p['fraction'] for p in loc]),
           reasoning=sum(p['field']=='reasoning' for p in loc),
           first_half=sum(p['fraction']<=.5 for p in loc))
    y.update({c:sum(o['label']==c for o in obs) for c in codes})
    if hand:
        ordered=[o for o in obs if o['locus'] and o['obstruction']]
        y.update(ordered=len(ordered),
                 prior=sum(o['obstruction']['word']<o['locus']['word'] for o in ordered),
                 same=sum(o['obstruction']['word']==o['locus']['word'] for o in ordered),
                 later=sum(o['obstruction']['word']>o['locus']['word'] for o in ordered))
    if not hand:
        y.update(literal_assumption=sum(x['literal_assumption'] for x in xs),both=sum(bool(x['license'] and x['gap']) for x in xs),
                 gap_first=sum(bool(x['license'] and x['gap'] and x['gap_quote']['word']<x['license']['word']) for x in xs),
                 final_only=sum(x['method']=='final' for x in xs),
                 direct=sum(bool(x.get('final') and x['final']['word']==1 and len(x['final']['quote'].split())==x['words']) for x in xs),
                 cut=sum(x['cut'] for x in xs))
    return y

def agree(xs):
    a=[x for x in xs if x['out']=='A']
    loc=[x for x in xs if x['hand']['locus']]
    return dict(n=len(xs),alarms=len(a),account=sum(x['label']==x['hand']['label'] for x in a),
        direction=sum(x['direction']==x['hand']['direction'] for x in xs),
        gap=sum(x['gap']==x['hand']['gap'] for x in xs),
        hand_positions=len(loc),exact=sum(bool(x['locus'] and x['locus']['word']==x['hand']['locus']['word']) for x in loc),
        within_05=sum(bool(x['locus'] and abs(x['locus']['fraction']-x['hand']['locus']['fraction'])<=.05) for x in loc),
        confusion={c:dict(Counter(x['label'] for x in a if x['hand']['label']==c)) for c in codes})

def block(ps,xs):
    a=[x for x in xs if x['out']=='A']
    c=[x for x in xs if x['out']=='C']
    u=[x for x in a if x['mixed']]
    h=[x for x in a if 'hand' in x]
    hc=[x for x in c if 'hand' in x]
    cuts=[x for x in a if x['cut_path']]
    counts=Counter(''.join(p['pattern'] for p in ps))
    assert len(a)==counts['A']
    trip=[p for p in ps if '.' not in p['pattern']]
    return dict(draws=counts['A']+counts['C']+counts['X'],A=len(a),C=counts['C'],X=counts['X'],
        complete=len(trip),mixed=sum(p['mixed'] for p in ps),literal=sum(p['literal'] for p in ps),
        pure_mixed=sum(p['mixed'] and 'X' not in p['pattern'] for p in ps),
        partial=len(ps)-len(trip),partial_mixed=sum('.' in p['pattern'] and 'A' in p['pattern'] and 'C' in p['pattern'] for p in ps),
        overlap=sum(x['label']=='assume' for x in cuts),cut_path=len(cuts),cut_unreachable_first=sum(x['walk']['step']==1 and x['walk']['error']=='unreachable' for x in cuts),
        cut_later=sum(x['walk']['step']>1 for x in cuts),
        later=sum((x['walk']['step'] or 0)>1 for x in a),
        **{e:sum(x['walk']['error']==e for x in a) for e in ['absent','unreachable','mismatch','elsewhere']},
        alarms=summarize(a),mixed_A=summarize(u),mixed_C=summarize(c),
        hand_A=summarize(h,True),hand_C=summarize(hc,True),agreement=agree(h+hc))

def report():
    P=json.load(open(D/'prompts.json'))
    L=list(map(json.loads,open(D/'locus-labels.jsonl')))
    H=[x for x in L if 'hand' in x]
    assert len(H)==len(list(open(D/'hand.jsonl')))
    assert len({(p['subject'],p['sha']) for p in P})==len(P)
    core=[x for x in H if x['core_sample']]
    pairs=[x for x in H if x['hand']['sample']=='audit' and not x['core_sample'] and x['subject'] in seven and x['version']=='BN' and x['kind']=='dangling']
    assert len(pairs)==14
    def group(r):
        s,v,t=(r[f] for f in fields[:3])
        yield 'all'
        yield t
        if s in seven and v=='BN':yield 'seven BN '+t
        yield s+' '+v+' '+t
    pp,ll=defaultdict(list),defaultdict(list)
    for bucket,rs in [(pp,P),(ll,L)]:
        for r in rs:
            for g in group(r):bucket[g].append(r)
    groups=['all','dangling','patched','seven BN dangling','seven BN patched']
    groups += [s+' '+v+' '+t for t in ['dangling','patched'] for s in A.ORDER+list(T.SWITCH) for v in ['BN','PN','N','BS','BX'] if s+' '+v+' '+t in pp]
    blocks={g:block(pp[g],ll[g]) for g in groups}
    assert set(blocks)==set(pp)
    z=blocks['seven BN dangling']
    assert [z[x] for x in ['A','cut_path','cut_unreachable_first','cut_later']]==[546,527,418,109]
    lookup={(p['subject'],p['sha']):p['pattern'] for p in P}
    labels={(x['subject'],x['sha'],x['rep']):x for x in L}
    switches=[]
    for alias,(s,new,old) in T.SWITCH.items():
        for t in ['dangling','patched']:
            ps=pp[alias+' BN '+t]
            ids=[(p['sha'],j) for p in ps for j,ch in enumerate(p['pattern']) if ch!='.' and lookup[s,p['sha']][j]!='.']
            def match(sub):
                return summarize([labels[sub,i,j] for i,j in ids if lookup[sub,i][j]=='A'])
            switches.append(dict(model=s,kind=t,base=old,switch=new,common=len(ids),before=match(s),after=match(alias)))
    subsets={'core':core,'pair_A':[x for x in pairs if x['out']=='A'],'pair_C':[x for x in pairs if x['out']=='C'],
        'breadth':[x for x in H if x['hand']['sample']=='breadth'],'audit':[x for x in H if x['hand']['sample']=='audit'],'all':H}
    stats=dict(groups=blocks,switches=switches,validation={g:agree(xs) for g,xs in subsets.items()},
        readings={g:summarize(xs,True) for g,xs in subsets.items()},
        pair_same_direction=sum(len({x['hand']['direction'] for x in pairs if x['subject']==s})==1 for s in seven),
        mixed_prompts=[p for p in P if p['mixed'] or p['literal'] or ('.' in p['pattern'] and 'A' in p['pattern'] and 'C' in p['pattern'])])
    (D/'locus-stats.json').write_text(json.dumps(stats,indent=1,ensure_ascii=False)+'\n')
    markdown(stats,H,core,pairs)

def markdown(S,H,core,pairs):
    blocks=S['groups']
    z=blocks['seven BN dangling']
    a,c=z['mixed_A'],z['mixed_C']
    u=S['readings']['core']
    v=S['validation']['all']
    lines=[]
    write=lines.append
    def table(cols,rs):
        write('| '+' | '.join(cols)+' |\n|'+'---|'*len(cols)+'\n'+'\n'.join(
            '| '+' | '.join('—' if i is None else str(i) for i in row)+' |' for row in rs)+'\n')
    def vec(b,cols):
        return [b[k] for k in cols.split()]
    write(f"""# Where the path breaks · IsoFlaw W · post hoc

**In the seven open 26–35B models under BN, the common move in the reading sample is to supply a missing transition.** Of three random dangling alarms per model, {u['assume']}/{u['n']} explicitly license a bridge and {u['gap']}/{u['n']} discuss the obstruction. Among the {u['located']} with a located candidate, the median sentence begins at word {u['word']:g}, median relative position {u['fraction']:.1%}; {u['first_half']}/{u['located']} occur in the first half. These are separate medians. In {u['prior']}/{u['ordered']} the missing link is stated **before** the candidate, in {u['same']} in the same sentence and in {u['later']} later. The other answer treats a first permit as a reassignment problem. This is a small equal-model sample, not a count out of 546.

**The matched contrast points to what happens after the check.** On the {z['mixed']} mixed prompts, a gap cue appears in {a['gap']}/{a['n']} alarms and {c['gap']}/{c['n']} correct draws. Both gap and license cues occur in {a['both']}/{a['n']} and {c['both']}/{c['n']}. In one hand-read pair per model, both sides discuss the gap in all seven pairs; {S['pair_same_direction']}/7 share the initial direction. {S['readings']['pair_C']['located']}/7 correct draws also work through a hypothetical alternative. The exercise of trying the alternative is not enough to predict submission.

**What replay proves.** There are {z['A']}/{z['draws']} alarms. {z['cut_path']}/{z['A']} retain the original violating walk in order with only deleted rules omitted; {z['cut_unreachable_first']}/{z['cut_path']} fail at rule one and {z['cut_later']}/{z['cut_path']} after a valid prefix. The count of {z['alarms']['both']} dual-cue answers is a different measure: overlap {z['overlap']}. On patched BN, {blocks['seven BN patched']['elsewhere']}/{blocks['seven BN patched']['A']} alarms are legal walks ending elsewhere, against {z['elsewhere']}/{z['A']} dangling. For those answers a claim about what counts as a violation can be the error.

**Read the tables by evidence level.** Replay and literal mentions are mechanical. Hand estimates below use selected passages, including early reasoning and conclusions; long repetitive answers were not exhaustively read. Script account agreement is {v['account']}/{v['alarms']} and exact position agreement {v['exact']}/{v['hand_positions']} where a hand position exists. Treat the automated labels as search aids only. No extrapolated category totals.
""")
    write((D/'protocol.md').read_text())
    write("""## Reading and calibration

Core = random three alarms per model above. Pair A/C = additional outcome-matched draws, one pair per model. Audit combines these with a rotating other-cell sample. Breadth = one alarm per remaining alarm-bearing dangling subject × wording stratum. All adds targeted examples; these rows overlap, do not add. Agreement: account among alarms, gap and direction among all, same word and within five percentage points among hand positions (including final-line fallbacks).""")
    table('sample n alarms account gap direction positions exact within_05'.split(),([g]+vec(y,'n alarms account gap direction hand_positions exact within_05') for g,y in S['validation'].items()))
    table(['hand ↓ / script →']+codes,([g]+[y.get(k,0) for k in codes] for g,y in v['confusion'].items()))
    def position(x):
        p=x['hand']['locus']
        return '—' if not p else f"{p['field']} {p['word']}/{x['words']} ({p['fraction']:.1%})"
    write('### Core and matched readings · BN dangling\n\nThe first 21 are the random core. Pair rows carry the same item ID. Positions refer to the candidate, not necessarily the account quote. See `hand.locus.quote` in the JSONL.')
    table(['subject','item','rep','sample','hand','gap','direction','gap word','first candidate'],(
        [x['subject'],x['item'],x['rep'],'core' if x['core_sample'] else 'pair '+x['out'],x['hand']['label'],int(x['hand']['gap']),x['hand']['direction'],x['hand']['obstruction']['word'],position(x)] for x in sorted(core,key=key)+sorted(pairs,key=key)))
    write('### Hand sample by subject, wording and cut\n\nEach A row pools all reading designs in that cell, including enriched examples; C is separate. No sample means no estimate. Start and gap use n; word and fraction are medians over located only.')
    def measures(title,entries,accounts=True):
        cols='n start gap F B neither located word fraction'
        if accounts:cols+=' '+' '.join(codes)
        table([title]+cols.split(),([g]+vec(y,cols) for g,y in entries))
    measures('stratum',[(g+' '+o,b['hand_'+o]) for g,b in blocks.items() for o in ['A','C'] if b['hand_'+o]['n']])
    write('## Thinking settings · BN\n\nOnly common item × rep slots, not an assumption that random draws are paired across runs. Denominator for alarms is slots; for other columns it is alarms in that setting. Pairs are base → switch; Gemma minimal is not off. Both = gap + license cues.')
    table('model kind settings slots alarms start gap both F B neither'.split(),(
        [x['model'],x['kind'],x['base']+' → '+x['switch'],x['common']]+[str(x['before'][k])+' → '+str(x['after'][k]) for k in 'n start gap both F B neither'.split()] for x in S['switches']))
    write("""## Draws, replay and disagreements

All includes switch subjects as separate observations. Seven BN = five base Qwens and two base Gemmas only. A/C/X partition draws. Absent rule, unreachable source, reachable but wrong source (mismatch) and legal walk (elsewhere) partition A by the **first** bad rule. Later = fails after at least one valid step. Cut path applies only to dangling. Mixed, literal and pure mixed use complete triples; literal allows cut none, pure excludes any X. Partial mixed is out of partial. The last section lists the IDs.""")
    cols='draws A C X absent unreachable mismatch elsewhere later cut_path complete mixed literal pure_mixed partial partial_mixed'
    table(['stratum']+cols.split(),([g]+vec(b,cols) for g,b in blocks.items()))
    write("""## Text screens · alarms

These count strings and candidate locations, **not semantic classes**. Start = exact name anywhere, including inventories. Literal = assumption/implicit/presumption vocabulary, even negated. Gap includes broad negative path language. Both requires gap and a non-question bridge cue anywhere; prior = first gap strictly before first such bridge. F/B/– use the earliest start traversal or target relation cue (F wins a tie). Direct = only the parsed answer, cut = cutoff. All use A. Located = illegal walks; word and fraction are medians over those, reasoning and final fallback are subsets of those. A fallback can miss earlier prose.""")
    cols='n start literal_assumption gap both gap_first F B neither direct cut located word fraction reasoning final_only'
    table(['stratum']+cols.split(),([g]+vec(b['alarms'],cols) for g,b in blocks.items() if b['A']))
    write("""## Same-prompt contrast · script only

All A and all C draws on complete mixed triples, not independent observations or equally weighted prompts. Columns show A / C counts out of their respective n. Word and fraction use located, not n. In C a located cue may just reject an alternative. Strata without mixed triples have no within-subject contrast.""")
    cols='n start gap both gap_first F B neither located word fraction'
    table(['stratum']+cols.split(),([g]+[' / '.join(str(b[o][k]) if b[o][k]!=None else '—' for o in ['mixed_A','mixed_C']) for k in cols.split()] for g,b in blocks.items() if b['mixed']))
    write('## Examples · hand account evidence\n\nIDs: subject / item / wording / cut / rep. The quote identifies the account, which may be later than the first use. For unchecked or unclear the absence of a check is judged from context. Noticed includes explicit acknowledgment of a particular unavailable rule; this need not establish global unreachability.')
    records=list(map(json.loads,open(D/'hand.jsonl')))
    for category,ids in [('assume',[7,14,19,67]),('noticed',[83,71,70]),('unchecked',[74,75,63]),('trace',[59,56,69,51]),('reframe',[37,42,43,29]),('unclear',[48,72,80]),('correct',[22,24,26,28])]:
        write('### '+category)
        for idx in ids:
            h=records[idx]
            assert h['label']==category
            write('- `'+' / '.join(str(h[f]) for f in ['subject','item','version','kind','rep'])+'` — “'+h['quote']+'”')
    write("""## Disagreement index

Grouped by subject × wording × kind. Positions are reps 0,1,2. A sequence; C correct none; X other; dot missing. Parentheses give the raw pattern (N = any parsed none) if a cutoff none affects the reading. Only complete patterns with A and C count as mixed. See `prompts.json` for all denominators and prompt IDs.""")
    by=defaultdict(list)
    for p in S['mixed_prompts']:
        raw=p['raw']
        token=p['pattern']+(' ('+raw+')' if raw!=p['pattern'].replace('C','N') else '')
        by[' '.join(p[f] for f in fields[:3])].append(p['item']+':'+token)
    for g,items in by.items():
        write('### '+g+' · '+str(blocks[g]['mixed'])+'/'+str(blocks[g]['complete'])+' complete mixed\n\n'+' · '.join('`'+item+'`' for item in items))
    (D/'locus-results.md').write_text('\n\n'.join(lines)+'\n')

if __name__=='__main__':
    run()
