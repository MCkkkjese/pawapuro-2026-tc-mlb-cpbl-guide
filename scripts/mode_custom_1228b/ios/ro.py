import sys;sys.path.insert(0,'.')
import mem,numpy as np
b=mem.b();a,e=0x2e84000,0x5051000
f=np.fromfile('ios/i1/main.patched.bin','u1',e-a,offset=a)
bad=[]
for o in range(a,e,0x100000):
  n=min(0x100000,e-o);r=np.frombuffer(mem.rd(b+o,n),'u1');x=np.nonzero(r!=f[o-a:o-a+n])[0]
  bad+= [hex(o+int(k)) for k in x[:50]]
print('唯讀區被寫過的位元組',len(bad),bad[:40])
