from xa import *
import numpy as np,collections
W=np.asarray(w,dtype=np.uint32)
def ls(op,off,sh=0):return np.nonzero((W&0xfffffc00)==(op|((off>>sh)<<10)))[0]
st=collections.defaultdict(list)
for nm,op,off,sh in(('sb128',0x39000000,0x128,0),('sh128',0x79000000,0x128,1),('sb124',0x39000000,0x124,0),('sb12a',0x39000000,0x12a,0)):
  for i in ls(op,off,sh):st[f(int(i))].append((nm,hex(int(i)*4)))
rd=collections.defaultdict(set)
for nm,op,off,sh in(('lb128',0x39400000,0x128,0),('lb124',0x39400000,0x124,0),('w10c',0xb9400000,0x10c,2),('lh11a',0x79400000,0x11a,1)):
  for i in ls(op,off,sh):rd[f(int(i))].add(nm)
for k,v in st.items():
  if any(x[0]=='sb128' for x in v) and ('w10c' in rd[k] or 'lb124' in rd[k]):print(k,v[:8],rd[k])
a=np.nonzero(((W&0xfffffc00)==0x51403400))[0]
for i in a:
  if any((int(W[i+j])&0xfffffc00)==0x511b6000 for j in range(1,6)):print('減55000',hex(int(i)*4),f(int(i)))
