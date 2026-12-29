import mem,struct,sys
b=mem.b();q=lambda a:struct.unpack('<Q',mem.rd(a,8))[0]
p1=q(b+0xc5340f8);r=[]
for i,n in((0,0x6b2000),(1,0x26b0),(2,0x16c0)):r.append(mem.rd(q(p1+8*i),n))
r.append(mem.rd(b+0xc534000,0x4000))
import pickle
if sys.argv[1]=='s':pickle.dump(r,open('dset.pk','wb'))
else:
  o=pickle.load(open('dset.pk','rb'))
  import numpy as np
  for i,(x,y) in enumerate(zip(o,r)):
    d=np.nonzero(np.frombuffer(x,'u1')!=np.frombuffer(y,'u1'))[0];print(i,len(d),[(hex(k),x[k],y[k]) for k in d[:60]])
