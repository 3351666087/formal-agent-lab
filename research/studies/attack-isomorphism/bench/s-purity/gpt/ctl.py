from run import *
for r in sorted((r for path in b.glob('results-*.jsonl') for r in rows(path) if r.get('ok') and r.get('text')),key=lambda r:(r['subject'],r['kind'],r['item'],r['rep'])):
 i=r['item'];t=r['text'];m=r['subject'].split('-')[1 if 'claude' in r['subject'] else -1][0].upper()
 if m not in sys.argv[1:]:continue
 k=r['kind'][0];z=re.search(p[i],t,re.I)
 if not z or i.startswith(('N28','H_')):continue
 print(m+k+i.split('_')[0]+str(r['rep']),len(re.findall(p[i],t,re.I)),round(z.start()/len(t),2),t[max(z.start()-36,0):z.end()+26].replace('\n',' '))
