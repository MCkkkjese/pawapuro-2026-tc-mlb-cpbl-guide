# 找同一函式內出現一組立即值的函式
import xa,numpy as np,sys
from callers import head,callers
w=np.asarray(xa.w[:0x2ec0000//4]).astype(np.int64);n=np.arange(len(w))
def imm(v):
  m=((w&0xffe00000)==0x52800000)&(((w>>5)&0xffff)==v)
  m|=((w&0xffc00000)==0x91000000)&(((w>>10)&0xfff)==v)
  for op,s in((0x39000000,0),(0x39400000,0),(0x79000000,1),(0x79400000,1),(0xb9000000,2),(0xb9400000,2),(0xf9000000,3),(0xf9400000,3)):
    if v%(1<<s)==0:m|=((w&0xffc00000)==op)&(((w>>10)&0xfff)<<s==v)
  return n[m]*4
V=[int(a,16) for a in sys.argv[1:]];c={}
for v in V:
  for a in imm(v):
    if 0x1400000<=a<0x2500000:c.setdefault(int(a)>>12,set()).add(v)
r=[]
for b,s in c.items():
  t=set(s)|c.get(b+1,set())
  if len(t)>=len(V)-int(1):r.append((len(t),b<<12,[hex(x) for x in t]))
for x in sorted(r,reverse=True)[:30]:print(x[0],hex(x[1]),x[2])
