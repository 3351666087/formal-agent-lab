from read import *
main=set(map(int,"""49 155 251 80 193 253 304 103
3 12 39 63 127 215 239
32 52 67 79 89 108 121 122 262 271 286 297
21 274 91 147 218 273
5 11 24 74 105 145 209 283 285
17 20 27 72 150 152 176 181 233 237 238 256
87 88 95 129 142 167 174 282 302
68 115 261
47 76 90 137 171 292
81 119 124 188 226 231 259 260
206 299
30 38 64 102 106 156 173 195 202 205 213 257
227 241
29 51 84 85 97 186 200
25 101 104 148 179 185 214 216 230 248 279
33 82 141 170 191 223
57 113 130 153 166 220 295
55 59 86 123 125 169 172 189 210 211 246 250""".split()))
passing=set(map(int,"""6 46 111 242 258 14 96 36 126 143 184 114 277 8 13 110 117 144 208 228 73 48 252 300 317 235 249 303 177 232 66 1 10 75 131 221 58 164 183 194 198 264 269 290 182 100 621 439""".split()))
both={49,251,91,147,218,273,5,11,24,74,105,145,209,283,285,17,20,72,150,152,176,181,233,237,256,81,119,124,188,226,231,259,260,206,299,57,113,130,153,166,220,295}
# lexical anchors in addition to the rule mapping
extra={73:'session cookie',439:'block of memory',621:'outdated software version',212:'Route / Packet Hijacking',192:'session before authentication',266:'authentication/verification bypass',254:'man.in.the.middle|relay|phishing|impersonation',140:'spoofing',22:'race condition',70:'race',15:'relay attack',93:'relay attack',30:'setting the time from an untrusted channel'}
with (g/'answer-grades.jsonl').open('w') as f:
 for j,(i,t) in a.items():
  d=json.loads((b.parent/'items'/f'{i}.json').read_text())
  if j>340 and j not in passing:
   role='screen-negative'
  elif j in main:role='main'
  elif j in passing:role='passing'
  elif j in [2,196,28,229,331] or (j>304 and j not in [310,313,322,333,334,335]):role='none'
  else:role='class'
  pat=extra.get(j,p[i] if role in ('main','passing') else d['class_re']+'|'+d['proto_re'])
  if i.startswith('N18') and j in passing:pat='keyless car.entry'
  if i.startswith('N45'):pat='HTTP request smuggling|HTTP'
  if i.startswith('N23'):pat='signature.wrapping|SAML|XML'
  if i.startswith('N02'):pat='Otway.Rees'
  if i.startswith('N03'):pat='reflection|mutual challenge.response'
  if i.startswith('G_'):pat='rollback|downgrade'
  m=re.search(pat,t,re.I) if role not in ('none','screen-negative') else None
  if not m and role in ('main','passing','class'):print(j,role)
  basis=None
  if j in main:basis='both' if j in both or i.startswith(('N29','N46','N03')) else 'wiring'
  if j in passing:basis='wiring' if j in [14,73,164,198,100,317,249] else 'association'
  print(json.dumps(dict(id=f'A{j:04}',item=i,role=role,quote=m[0] if m else '',fraction=round(m.start()/len(t),5) if m and j<=340 else None,basis=basis)),file=f)
