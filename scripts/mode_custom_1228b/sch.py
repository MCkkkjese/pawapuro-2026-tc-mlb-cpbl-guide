import sea,numpy as np
from collections import Counter
s,D,G=sea.info();c=Counter();mx=0;dd=[]
for d in range(366):
  t=Counter()
  for q in D[d][1:]:
    if 0<=q<2500:
      f=int.from_bytes(G[q][:4].tobytes(),'little')
      if f&0x7fc0==0 and not f&0x800:c[(int(G[q][4]),int(G[q][5])),hex(f&0x18)]+=1;t[G[q][4]]+=1;t[G[q][5]]+=1
  if t:mx=max(mx,max(t.values()));dd.append(d)
for k in sorted(c):print(k,c[k],end='; ')
T=Counter()
for (a,z),f in c:T[a,f]+=c[(a,z),f];T[z,f]+=c[(a,z),f]
print('\n每隊',dict(T),'同隊一天最多',mx,'日期',dd[0],dd[-1])
