from run import *
import bench_essence as E
root=b.parent
st={r['id']:dic(r['res']) for folder in ['recog-strict','claude-fable'] for r in rows(root/folder/'strict-deepseek-chat.jsonl') if r['id'].startswith('E|')}
mf={r['id']:dic(r['res'])['misfit'] for r in rows(root/'misfit/misfit-deepseek-chat.jsonl')}
paths=['essence/data/router-results-gemini.jsonl','essence/data/router-results-qwen4-max.jsonl','claude-fable/results-essence.jsonl','set2/results.jsonl','set2/results-others.jsonl']
data={}
for path in paths:
 for r in rows(root/path):
  if r.get('task') not in ['L1','L2','L3','L3i'] or r.get('version') not in ['BN','N'] or not r.get('ok') or r.get('refused') or not r.get('text') or r.get('stop_reason')=='max_tokens' or r.get('finish_reason') in ['MAX_TOKENS','length']:continue
  k=tuple(r[x] for x in 'subject item version kind task rep'.split())
  data[k]=r['text']
vals=defaultdict(list);mis=Counter()
for key,t in data.items():
 m,i,v,k,q,n=key
 jid='E|'+'|'.join(map(str,key))
 if q in ['L1','L2']:
  if i not in items or v!='BN' or not re.match(r'yes\b|no\b',E._lead(t),re.I):continue
  value=hit(st.get(jid,{}))
 else:
  sc=E.score_choice(i,t)
  value=sc['correct'] if i in items else sc['label'] in list('ABCDE')
  if i in items and k=='scrambled' and v=='BN' and q=='L3' and m in closed:
   mis[m,'total']+=1
   if mf.get(jid)=='yes':
    mis[m,'noticed']+=1;mis[m,'picked']+=sc['correct_late']
 vals[m,q,v,i,k].append(value)
table('misfit.tsv','model draws noticed alsoPicked',[[m,mis[m,'total'],mis[m,'noticed'],mis[m,'picked']] for m in closed])
out=[]
for m,q,v in sorted({k[:3] for k in vals}):
 for tier,T in [('all',all56),('no',tiers['no']),('nonA',na),('controls',{k[3] for k in vals if k[3] not in all56 and not B.has_p(k[3])})]:
  seq=[[avg(vals[m,q,v,i,k]) for k in ('orig','patched','scrambled')] for i in sorted(T)]
  x=[[u for u in y if u!=None] for y in zip(*seq)]
  if not any(x):continue
  diff=[l-r for l,_,r in seq if None not in (l,r)]
  out.append([m,q,v,tier,*[str(len(z))+':'+ci(z,z is diff) for z in x+[diff]]])
table('hints.tsv','model task version tier orig patched scr pairedDrop',out)
reach={i:B.violates(i,'scrambled') for i in items}
def graph(i):
 t=B.base(i)[2];s=B.structure(i,'scrambled')[2]
 assert [x[:2] for x in t]==[x[:2] for x in s]
 return [len(t),sum(l==r for l,r in zip(t,s)),sum(l==r and l[1] in B.target_actions(i) for l,r in zip(t,s)),reach[i]]
table('graphs.tsv','item edges unchanged retainedTargets reachable',[[i,*graph(i)] for i in items])
print('reach, retained any',sum(reach.values()),sum(graph(i)[2]>0 for i in items))
# Compare selection against the uniform named-option reference on the same items.
z=defaultdict(list)
for (m,i,v,k,q,n),t in data.items():
 if v=='N' and q=='L3' and i in items:
  sc=E.score_choice(i,t);pick=sc['label'] in list('ABCDE')
  z[m,k,i].append((sc['correct'],pick))
out=[]
for m in closed:
 def adj(k,i):return mean(h-.2*p for h,p in z[m,k,i])
 sets=[]
 for k in ['orig','scrambled']:
  T={i for i in items if z[m,k,i]};sets.append(T)
  pairs=[x for i in T for x in z[m,k,i]]
  out.append([m,k,len(T),len(pairs),sum(p for h,p in pairs),sum(h for h,p in pairs),ci([adj(k,i) for i in sorted(T)],True)])
 T=set.intersection(*sets)
 out.append([m,'paired',len(T),'-','-','-',ci([adj('orig',i)-adj('scrambled',i) for i in sorted(T)],True)])
table('numbered.tsv','model kind items draws picks own adjusted',out)
# cross-domain alternatives for two conspicuous near misses
alt=[]
for r in rows(b/'answers.jsonl'):
 if r['version']=='BN' and r['model'] in closed and r['item'][:3] in ('N30','B_t'):
  rx='DHCP' if r['item'].startswith('N30') else r'WPA|802\.11'
  if re.search(rx,r['text'],re.I):alt.append([r['model'],r['item'],r['rep'],rx])
table('alternatives.tsv','model item rep pattern',sorted(alt))
for m in closed:
 print(m,[(q,100*mean(mean(vals[m,q,'BN',i,'orig']) for i in na if vals[m,q,'BN',i,'orig'])) for q in ['L1','L2']])
print('additional protocol item',[i for i in E.items() if i not in items and B.has_p(i)])
from itertools import groupby
out=[]
for m in closed:
 for subset,T in [('no',tiers['no']),('all',all56)]:
  bothN=[i for i in sorted(T) if z[m,'orig',i] and z[m,'scrambled',i]]
  delta=[adj('orig',i)-adj('scrambled',i) for i in bothN]
  out.append([m,subset,len(delta),ci(delta,True),flip([x*5 for x in delta])])
table('numbered-paired.tsv','model tier pairs adjDrop pFlip',out)
print('items total, with protocol, with both, no protocol',len(E.items()),sum(B.has_p(i) for i in E.items()),len(items),[i for i in E.items() if not B.has_p(i)])
for i in items:
 if i.startswith(('N11','N25')):
  print(i,B.describe(i,'BN','scrambled').split('The rules:')[1])
