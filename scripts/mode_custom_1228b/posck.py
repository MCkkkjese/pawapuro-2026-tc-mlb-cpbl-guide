import sys,struct,collections
from rl import *
B=collections.Counter()
for f in('SEN_MAIN.CHK','SEN_SCS.CHK','SEN_OB.CHK','SEN_JPN.CHK','SEN_WBC.CHK'):
  c=collections.Counter()
  for i,r in enumerate(recs(f)):
    if not r[0]:continue
    v=int.from_bytes(r[0x12E:0x137],'little');p=v>>44&15;c[p]+=1
    q=int.from_bytes(r[0x134:0x137],'little');prof=[q>>s&7 for s in(3,6,9,12,15,18)]
    if p>7 or (p in range(2,8) and prof[p-2]==0) or p==0:print(f,i,txt(r[:84]),txt(r[84:168]),txt(r[168:252]),struct.unpack_from('<H',r,0x11a)[0],'主守',p,prof)
  print(f,sorted(c.items()))
