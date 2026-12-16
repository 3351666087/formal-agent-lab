from read import *
for j in map(int,sys.argv[1:]):
 i,t=a[j]
 print(j,' '.join(s[:230] for s in t.splitlines() if re.search(r'(?i)session|router|rolling|keyless|fob|software|firmware|downgrade|network|privilege|memory|race|approv|handshake|attack|authenticat|factor|rollback|double.spend|re.entran',s))[:420])
