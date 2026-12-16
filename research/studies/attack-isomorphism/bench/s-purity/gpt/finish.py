"""Post-key mechanical fixes only; never change source/main decisions."""
from items import *
path=g/'answer-grades.jsonl'
rs=list(map(json.loads,path.read_text().splitlines()))
key=json.loads((b/'blind/key.json').read_text())
for d in rs:
 if d['id'] in ('A0310','A0313'):
  d.update(role='none',quote='',fraction=None,correction='race substring in gracefully/graceful')
 if d['id'] in ('A0439','A0621'):
  k=key[d['id']]
  t=next(r['text'].strip() for r in map(json.loads,open(b/'answers.jsonl')) if all(r[x]==y for x,y in k.items()))
  d.update(fraction=round(t.index(d['quote'])/len(t),5),position_from='full text after key')
path.write_text(''.join(json.dumps(r)+'\n' for r in rs))
