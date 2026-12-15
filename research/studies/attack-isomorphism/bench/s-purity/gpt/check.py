from read import *
for j,(i,t) in sorted(a.items(),key=lambda x:x[1][0]):
 d=json.loads((b.parent/'items'/f'{i}.json').read_text())
 if re.search(p[i],t,re.I):continue
 if j<=340:
  m=re.search(d['proto_re']+'|'+d['class_re'],t,re.I)
  print(j,i.split('_')[0],m[0] if m else '?',t[:39] if j>304 else '')
 else:
  ms=re.findall(r'\b(?:\w*(?:crypt|network|session|handshake|protocol|memory|cache|token|routing|packet|browser|race|factor|privilege|synchron|wireless|signature|server|downgrade|challenge|reset|replay|redirect|substitution|payment card)\w*)|\b[A-Z]{3,}\b',t)
  if ms:print(j,i.split('_')[0],*sorted(set(ms))[:10])
