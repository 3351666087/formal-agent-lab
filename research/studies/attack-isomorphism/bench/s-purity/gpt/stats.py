from collections import Counter
def flip(d):
 # Exact paired item sign randomization. Cells have 1,2,3 draws.
 a=[round(x*6) for x in d if x]
 assert all(abs(6*x-round(6*x))<1e-8 for x in d)
 counts={0:1}
 for x in a:
  tmp=Counter()
  for y,n in counts.items():
   tmp[y+x]+=n;tmp[y-x]+=n
  counts=tmp
 return sum(n for y,n in counts.items() if abs(y)>=abs(sum(a)))/2**len(a)
