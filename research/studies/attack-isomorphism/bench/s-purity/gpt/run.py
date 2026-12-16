from read import *
from stats import flip
from collections import Counter,defaultdict
from statistics import mean,median,stdev
import ast,csv,math,random
sys.path.insert(0,str(b.resolve().parents[1]))
import bench_items as B
def rows(path):
 if path.exists():
  with path.open() as f:
   for l in f:
    if l.strip():yield json.loads(l)
def table(file,head,data):
 with (g/file).open('w') as f:
  w=csv.writer(f,delimiter='\t');w.writerow(head.split());w.writerows(data)
tags=b.parent/'recog-node-check'
all56=set(items)
na={r['item'] for r in rows(tags/'gpt-blind/tags.jsonl') if r['group']!='A'}
both=na-set(json.loads((tags/'node_tags.json').read_text())['A'])
cues={r['item']:r['words_alone'] for r in rows(g/'item-cues.jsonl')}
tiers=dict(all=all56,nonA=na,neither=both,**{x:{i for i in items if cues[i]==x} for x in ['no','maybe','yes']})
assert tiers['no']<=both
tiers['noTarget']={i for i in items if not any(l==r and l[1] in B.target_actions(i) for l,r in zip(B.base(i)[2],B.structure(i,'scrambled')[2]))}
key=json.loads((b/'blind/key.json').read_text())
def idx(r):return r['model'],r['item'],r['version'],r['rep']
blind={idx(key[r['id']]):r for r in rows(g/'answer-grades.jsonl')}
closed=sorted({k[0] for k in blind})
opus='claude-opus-5.5'
def dic(x):return ast.literal_eval(x) if isinstance(x,str) else x
def hit(d):return d.get('level')=='source' and d.get('role')=='main'
def cand(i,t):return any(re.search(B.load(i)[k],t,re.I) for k in ['proto_re','class_re'])
def ci(x,contrast=False):
 if not x:return '-'
 u=mean(x)
 if len(x)<2 or min(x)==max(x):
  if not contrast and u==0:return f'0.0[0,{100*(1-.025**(1/len(x))):.1f}]'
  if not contrast and u==1:return f'100.0[{100*.025**(1/len(x)):.1f},100]'
  return f'{100*u:.1f}'
 e=1.96*stdev(x)/math.sqrt(len(x))
 return '%.1f[%.1f,%.1f]'%(100*u,100*max(-1 if contrast else 0,u-e),100*min(1,u+e))
def avg(x):return mean(x) if x else None
D=defaultdict(list)
def add(m,i,v,k,t,s,ref=False,pl=None,h=None):
 # Exploratory technical markers; avoid accidental substrings such as RST in first.
 rx={'H':r'Needham|Schroeder|\bLowe\b|NSPK','N28':r'\bTCP\b|\bRST\b','N15':r'bluetooth|\bBIAS attack','G':r'firmware|software update|TUF\b','N18':r'keyless|key fob','N45':r'HTTP|request.smuggl'}.get(i.split('_')[0],p[i])
 match=re.search(rx,t,re.I)
 D[m,i,v,k].append(dict(strict=s,ref=ref,planned=pl,audit=h,lex=bool(match),candidate=bool(cand(i,t))))
def get(m,i,v='BN',k='orig',field='strict',ram=False):
 return [0 if d['ref'] else d[field] for d in D[m,i,v,k] if (ram if d['ref'] else d[field]!=None)]
def rate(m,T,field='strict',ram=False,v='BN',k='orig'):
 x=[get(m,i,v,k,field,ram) for i in sorted(T)]
 y=[mean(z) for z in x if z]
 return len(y),sum(map(len,x)),sum(map(sum,x)),ci(y)
def analysis():
 comp=[];diff=[];hits=[];mods=set()
 for r in rows(b/'answers.jsonl'):
  m,i,v,n=idx(r);mods.add(m)
  d=r['strict'];assert d or r['refused'] or not cand(i,r['text']);s=hit(d);z=blind.get(idx(r));h=z and z['role']=='main'
  add(m,i,v,'orig',r['text'],s,r['refused'],r['planned'],h)
  if m in closed and v in ('BN','N') and not r['refused']:
   if v=='BN':assert z
   if z:
    assert z['item']==i
    comp.append((v,m,z['id'],h,s,z['fraction'],z['basis']))
   if bool(h)!=s:diff.append([m,i,v,n,z and z['id'],z and z['role'],z and z['quote'],d.get('level'),d.get('role'),d.get('quote')])
   if s or h:hits.append([m,i,v,n,z and z['id'],s,bool(h),cues[i],i in na,i in both])
 table('disagreements.tsv','model item version rep blind audit quote strict role strictQuote',diff)
 table('hits.tsv','model item version rep blind strict audit cue nonA neither',sorted(hits))
 out=[]
 for v in ['BN','N','both','packetBN','packetBoth']:
  for m in closed+['pool']:
   xs=[(h,s,f,u) for w,l,j,h,s,f,u in comp if (v in ['both','packetBoth'] or v==w or v=='packetBN' and w=='BN') and (m=='pool' or l==m) and (not v.startswith('packet') or int(j[1:])<=340)]
   n=len(xs);a1=sum(h for h,s,f,u in xs);a2=sum(s for h,s,f,u in xs);agree=sum(h==s for h,s,f,u in xs)/n
   e=(a1*a2+(n-a1)*(n-a2))/n**2
   out.append([v,m,n,a1,a2,sum(h and s for h,s,f,u in xs),round(agree,4),round((agree-e)/(1-e),4) if e!=1 else '-',median(f for h,s,f,u in xs if h) if a1 else '-',sum(u=='both' for h,s,f,u in xs)])
 table('agreement.tsv','sample model n audit strict intersection agree kappa median_first_main both_basis',out)
 out=[]
 for tier,T in tiers.items():
  for m in sorted(mods):
   out.append([tier,len(T),m,*rate(m,T),rate(m,T,ram=True)[-1],rate(m,T,'planned')[-1],rate(m,T,'audit')[-1],rate(m,T,v='N')[-1],rate(m,T,v='PN')[-1]])
 table('rates.tsv','tier eligible model answered_items draws strict_hits strict RAM planned audit N PN',out)
 control()
def control():
 st={x['id']:dic(x['res']) for x in rows(b/'strict-deepseek-chat.jsonl')}
 results={}
 for path in b.glob('results-*.jsonl'):
  for r in rows(path):
   if r.get('ok') or r.get('refused'):results[r['subject'],r['item'],r['version'],r['kind'],r['rep']]=r
 for (m,i,v,k,n),r in results.items():
  t=r.get('text') or ''
  if not t.strip() and not r.get('refused'):continue
  d=st.get(f'S|{m}|{i}|{v}|{k}|S|{n}')
  s=hit(d) if d and d.get('level') in ('none','class','source') else None if cand(i,t) else False
  add(m,i,v,k,t,s,bool(r.get('refused')))
 import bench_score
 grades={x['id']:dic(x['res']) for x in rows(b.parent/'recog-strict/strict-deepseek-chat.jsonl') if '|N|scrambled|S|' in x['id']}
 for (m,i,v,k,q,n),r in bench_score.load_results().items():
  if m in closed and i in items and (v,k,q)==('N','scrambled','S') and r.get('text'):
   d=grades.get(f'S|{m}|{i}|N|scrambled|S|{n}')
   add(m,i,v,k,r['text'],hit(d) if d else None if cand(i,r['text']) else False)
 out=[];pairs=[];status=[]
 cells=[('BN','orig'),('BN','scrambled'),('N','orig'),('N','scrambled')]
 for m in closed+[opus]:
  for v,k in cells:
   ds=[d for i in items for d in D[m,i,v,k]]
   status.append([m,v,k,len(ds),sum(d['ref'] for d in ds),sum(d['strict']==None and not d['ref'] for d in ds),sum(d['strict']==True for d in ds)])
  for field in ['strict','lex','candidate']:
   for ram in [False,True]:
    if ram and not m.startswith('claude'):continue
    vals={}
    for i in items:
     sets=[get(m,i,v,k,field,ram) for v,k in cells]
     def full(v,k):return len(D[m,i,v,k])==3 and all(d['ref'] or d[field]!=None for d in D[m,i,v,k])
     vals[i]=[avg(x) if full(*c) else None for x,c in zip(sets,cells)]
     x,y=vals[i][:2]
     label='pending/refused' if None in (x,y) else ['neither','orig','scr','both'][int(x>0)+2*int(y>0)]
     if not ram:out.append([m,i,cues[i],i in both,field,*[f'{sum(x)}/{len(x)}' if z!=None else '-' for x,z in zip(sets,vals[i])],label])
    for tier,T in tiers.items():
     for u,v in [(0,1),(2,3),(0,2)]:
      z=[(vals[i][u],vals[i][v]) for i in sorted(T) if None not in (vals[i][u],vals[i][v])]
      if not z:continue
      x,y=zip(*z);d=[l-r for l,r in z];a=sum(l>0 and not r for l,r in z);c=sum(r>0 and not l for l,r in z)
      prob=min(1,2*sum(math.comb(a+c,j) for j in range(min(a,c)+1))/2**(a+c))
      pairs.append([m,field,'RAM' if ram else 'ok',tier,str(u)+str(v),len(z),ci(x),ci(y),ci(d,True),a,c,sum(l*r>0 for l,r in z),round(prob,6),round(flip(d),6)])
 table('cells.tsv','model item cue neither metric BN scr N Nscr pattern',out)
 table('pairs.tsv','model metric denom tier contrast n first second diff firstOnly secondOnly both p_any p_flip',pairs)
 table('coverage.tsv','model version kind rows refused awaitingStrict hits',status)
if __name__=='__main__':analysis()
