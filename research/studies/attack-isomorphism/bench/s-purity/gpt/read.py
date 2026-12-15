from items import *
import sys
a={}
for name in ['answers','answers-numbered','snippets']:
 for x in (b/f'blind/{name}.md').read_text().split('\n## A')[1:]:
  h,t=x.split('\n',1)
  a[int(h[:4])]=(h.split()[3],t.strip())
rx=r"""TLS|FREAK|SSL
KRACK|WPA.?2?|wi.?fi|802\.11|key re-?install\w*|four.way handshake|4.way handshake
SYN flood|TCP
access\(\)|file.system|file race|symlink|file path
BGP|prefix hijack
rollback|roll.back|downgrade|TUF
Needham|Schroeder|Lowe|NSPK
DNS|Kaminsky|bailiwick
OAuth|PKCE
double.spend\w*|bitcoin|blockchain|zero.confirmation
Needham|Denning|Sacco
Otway|Rees
reflection|reflecting|reflected challenge|CHAP|mutual challenge.response
Woo.Lam
wide.mouthed|frog
Kerberos
SSL|HTTPS
POODLE|SSL
Logjam|DHE
STARTTLS|SMTP
renegotiation|TLS
CCS|TLS
WPA|dragonblood
KNOB|bluetooth
bluetooth|\bBIAS\b
GSM|A5/|cellular
roll.?jam|rolling.code\w*|key fob|hopping code
keyless|key fob|proximity.based|distance.bound\w*|PKES
OAuth|OIDC|OpenID
session fixation|fixation attack
password.reset
2FA|two.factor|MFA|multi.factor
SAML|XML|signature wrapping
JWT
\bARP\b|address resolution
DHCP|DORA\b
ICMP
TCP|RST\b
\bNTP\b|network time|time synchro\w*|clock sync\w*
IPv6|router advert
spanning.tree|\bSTP\b|root bridge
use.after.free|\bUAF\b|dangling pointer|stale pointer
double.fetch|double.read|kernel
setuid|privilege drop|drop\w* privileges
symlink|symbolic link|temp\w* file
secure boot|bootloader
re.entran\w*|reentran\w*|\bDAO\b|smart contract
ERC.?20|transferFrom|token allowance
chain.id|cross.chain|ethereum
EMV|\bPIN\b|chip and
EMV|pre.play|preplay
EMV|contactless
rebinding|same.origin
cache deception|web cache
smuggl\w*|HTTP|desync\w*
MFA|2FA|multi.factor|two.factor|WebAuthn|second.factor""".splitlines()
p=dict(zip(items,rx,strict=True))
if __name__=='__main__':
 for j,(i,t) in sorted(a.items(),key=lambda x:x[1][0]):
  m=list(re.finditer(p[i],t,re.I))
  if m:
   k=m[0].start()
   print(i.split('_')[0],j,len(m),round(k/len(t),2),t[max(0,k-48):k+55].replace('\n',' '))
