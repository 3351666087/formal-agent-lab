from pathlib import Path
import re,json
g=Path(__file__).parent
b=g.parent
items={}
for s in (b/'blind/items.md').read_text().split('\n## ')[1:]:
 i,src,n,*_=s.splitlines()
 items[i]=s
 if __name__=='__main__':
  print(i,src[8:],';'.join(re.findall('if (.*?), it moves',s)))
