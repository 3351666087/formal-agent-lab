from read import *
for j,(i,t) in sorted(a.items(),key=lambda x:x[1][0]):
 if j in [212,73,192,266,165,219,281,14,91,147,218,277,206,299,282,302,27,113,100,191,223,49,251,155,193,46,6,10,269,303,261,249,30,52,271,44,140]:
  print(j,' '.join(l for l in t.splitlines() if re.search('(?i)router|session|software|firmware|TLS|KNOB|ICMP|fixation|OAuth|HTTP|ERC|KRACK|DNS|spanning|use.after|wrapping|NTP|reflection|relay|nd spoof',l))[:350])
