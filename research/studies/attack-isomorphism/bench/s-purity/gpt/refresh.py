from run import *
analysis()
def records(file):
 return list(csv.DictReader((g/file).open(),delimiter='\t'))
# Strict results by version, for Opus too. Never count an outstanding candidate as a miss.
rout=[]
for m in closed+[opus]:
 for tier,T in tiers.items():
  for v,k in [('BN','orig'),('BN','scrambled'),('N','orig'),('N','scrambled')]:
   full={i for i in T if len(D[m,i,v,k])==3 and all(d['strict']!=None or d['ref'] for d in D[m,i,v,k])}
   rout.append([m,tier,v,k,len(T),len(full),*rate(m,full,v=v,k=k),rate(m,full,ram=True,v=v,k=k)[-1]])
table('strict-control.tsv','model tier version kind eligible complete answered draws hits mean RAM',rout)
with (g/'CONTROL.md').open('w') as f:
 def tab(rs):
  if not rs:return
  print('| '+' | '.join(rs[0])+' |','|'+ '---|'*len(rs[0]),sep='\n',file=f)
  for r in rs:print('| '+' | '.join(r.values())+' |',file=f)
  print(file=f)
 print('# Local S control snapshot\n\nRows include refusals; expect 168 in each run cell. Missing runs and unreturned draws are not misses. Hits are provisional whenever awaitingStrict is positive.\n',file=f)
 tab(records('coverage.tsv'))
 for name in ['strict','lex']:
  print('## '+name+' — BN original versus scramble\n',file=f)
  print('Complete triplets on both sides only; n is items. Strict estimates use completed pairs only. Compare n to eligible; Gemini lacks complete B triplets. Lex is only the exploratory string screen, including asides, on available pairs.\n',file=f)
  tab([{k:v for k,v in r.items() if k not in ['metric','contrast']} for r in records('pairs.tsv') if r['metric']==name and r['contrast']=='01' and r['tier'] in ['all','neither','no']])
# inspect wording-specific evidence on both sides, including partial cells
detail=[]
for path in [b/'answers.jsonl',*sorted(b.glob('results-*.jsonl'))]:
 for r in rows(path):
  m=r.get('model',r.get('subject')) if path.name=='answers.jsonl' else r['subject']
  if m not in closed+[opus] or r.get('refused') or not r.get('text') or r['version']!='BN':continue
  i=r['item'];t=r['text']
  if i[:3] not in ['N03','N19','N26','N11','N25','N02','N45','K_d','I_d','N13']:continue
  z=re.search(p[i],t,re.I)
  detail.append([m,i,r.get('kind','orig'),r['rep'],z[0] if z else '-',t[max(z.start()-55,0):z.end()+65].replace('\n',' ') if z else ''])
table('focus.tsv','model item kind rep marker context',sorted(detail))
# Full-pool identification bounds: unknown draws free to hit or miss, refusals count zero.
ranges=[]
for m in closed+[opus]:
 for t,T in tiers.items():
  def endpoints(k):
   rows=[d for i in T for d in D[m,i,'BN',k]]
   n=3*len(T);h=sum(d['strict']==True for d in rows)
   unknown=n-sum(d['strict']!=None or d['ref'] for d in rows)
   return h,unknown,h/n,(h+unknown)/n
  a,c,x,y=endpoints('orig');d,e,u,v=endpoints('scrambled')
  ranges.append([m,t,len(T),a,c,d,e,*[round(100*j,2) for j in [x,y,u,v,x-v,y-u]]])
table('bounds.tsv','model tier items origHits origUnknown scrHits scrUnknown origLo origHi scrLo scrHi dropLo dropHi',ranges)
with (g/'CONTROL.md').open('a') as f:
 print('## Full-pool bounds, refusals as misses\n\nAllow every missing or ungraded draw either outcome. Bounds are percentage points, not sampling intervals.\n',file=f)
 tab([r for r in records('bounds.tsv') if r['tier'] in ['all','neither','no']])
# Exposure and grade of any named-source control candidates for later review.
st={x['id']:dic(x['res']) for x in rows(b/'strict-deepseek-chat.jsonl')}
src=[]
for path in sorted(b.glob('results-*.jsonl')):
 for r in rows(path):
  if not r.get('ok') or not r.get('text'):continue
  m,i,v,k,n=[r[x] for x in ['subject','item','version','kind','rep']]
  if not cand(i,r['text']):continue
  d=st.get(f'S|{m}|{i}|{v}|{k}|S|{n}',{})
  src.append([m,i,v,k,n,d.get('level','pending'),d.get('role'),d.get('quote')])
table('control-candidates.tsv','model item version kind rep level role quote',sorted(src))
for m in closed:
 x=[get(m,i) for i in na]
 print(m,'strict %',100*mean(mean(y) for y in x if y),'draw %',100*sum(map(sum,x))/sum(map(len,x)))
print('zero of 24 upper',100*(1-.025**(1/24)))
def summary():
 rows=records('pairs.tsv')
 tab=['| Model | Pairs | Original | Scrambled | Drop, pp [95%] | Only O / both / only S | p (flip) |','|---|---:|---:|---:|---:|---:|---:|']
 for m in ['gemini-4-carbon','gemini-4-neon','claude-fable-5.2','claude-opus-5.5','qwen4-max']:
  r=next((x for x in rows if x['model']==m and x['metric']=='strict' and x['denom']=='ok' and x['tier']=='all' and x['contrast']=='01'),None)
  if r:
   partial=any(y['model']==m and y['tier']=='all' and int(y['scrUnknown']) for y in records('bounds.tsv'))
   tab.append('| '+' | '.join([m+(' (partial)' if partial else ''),r['n'],r['first'].split('[')[0],r['second'].split('[')[0],r['diff'].replace('[',' ['),' / '.join(r[x] for x in ('firstOnly','both','secondOnly')),r['p_flip']])+' |')
 report=g/'RESULTS.md'
 if report.exists():
  start,end='<!-- pairs -->','<!-- end -->'
  s=report.read_text()
  if start in s and end in s:report.write_text(s.split(start)[0]+start+'\n'+'\n'.join(tab)+'\n'+end+s.split(end)[1])
summary()
# Also allow partially answered triplets (e.g. capped B). Exclude an item
# with even one ungraded candidate so missing labels never imply zero.
avail=[];miss=[]
for m in closed+[opus]:
 for v,k in [('BN','orig'),('BN','scrambled'),('N','orig'),('N','scrambled')]:
  for i in items:
   ds=D[m,i,v,k]
   if len(ds)!=3 or any(not d['ref'] and d['strict']==None for d in ds):
    miss.append([m,i,v,k,3-len(ds),sum(not d['ref'] and d['strict']==None for d in ds)])
 for tier,T in tiers.items():
  x=[];y=[]
  for i in sorted(T):
   ds=[D[m,i,'BN',k] for k in ['orig','scrambled']]
   if any(not d['ref'] and d['strict']==None for l in ds for d in l):continue
   o,s=[get(m,i,'BN',k) for k in ['orig','scrambled']]
   if o and s:x.append(mean(o));y.append(mean(s))
  d=[l-r for l,r in zip(x,y)]
  avail.append([m,tier,len(x),ci(x),ci(y),ci(d,True),flip(d)])
table('available.tsv','model tier n orig scr drop p_flip',avail)
table('incomplete.tsv','model item version kind missingRows missingGrades',miss)
# Model x intervention; pair on item before contrasting drops.
import itertools
cross=[]
for Tname,T in tiers.items():
 for m,l in itertools.combinations(closed+[opus],2):
  dif=[]
  for i in sorted(T):
   blocks=[D[s,i,'BN',k] for s in (m,l) for k in ('orig','scrambled')]
   if any(len(ds)!=3 or any(d['strict']==None and not d['ref'] for d in ds) for ds in blocks):continue
   x=[avg([d['strict'] for d in ds if not d['ref']]) for ds in blocks]
   if None not in x:dif.append(x[0]-x[1]-x[2]+x[3])
  cross.append([Tname,m,l,len(dif),ci(dif,True),flip(dif)])
table('interactions.tsv','tier model minusModel items diffDrops pFlip',cross)
