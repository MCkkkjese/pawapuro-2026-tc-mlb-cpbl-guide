import numpy as np
from sfun import w
from collections import Counter,defaultdict
C=Counter();L=defaultdict(list);reg={}
for i in range(len(w)):
  x=int(w[i])
  if x&0x7fe00000==0x72a00000:
    h=x>>5&0xffff
    if 0x8a<=h<0xf0:
      for j in range(i-1,i-14,-1):
        y=int(w[j])
        if y&0x7fe00000==0x52800000 and y&31==x&31:
          v=h<<16|(y>>5&0xffff);C[v]+=1;L[v].append(hex(i*4));break
  elif x&0xffc00000==0x91400000 and 0x8ad<=(x>>10&0xfff)<0xef9:
    r=x&31;v=(x>>10&0xfff)<<12
    for j in range(i+1,i+8):
      y=int(w[j]) if j<len(w) else 0
      if y&0xffc00000==0x91000000 and (y>>5&31)==r:v+=y>>10&0xfff;break
    C[v]+=1;L[v].append(hex(i*4))
S=[v for v in sorted(C) if v&0xffff not in(1,) and (C[v]>1 or v%4==0)]
print(len(S))
for v in S:
  if 0xc60000<=v or v<0x935000 and v>0x8ad000:print(hex(v),C[v],L[v][0],end='; ')
