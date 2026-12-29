# 找目前畫面 v：掃 heap 找 [v+0x2f8]=grid 且 [v+0x328]=grid2，由 grid vtable 認
import sys,struct;sys.path.insert(0,'.')
import mem,numpy as np
b=mem.b();
def scan():
  for a,z,p in mem.regs():
    if p&2 and a>b and z<=0x80000000 and a>0x100000000:
      yield a,z
R=[r for r in scan()];print(len(R),[(hex(a),hex(z)) for a,z in R][:12])
