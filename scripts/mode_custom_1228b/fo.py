import mem,struct,numpy as np
def find(vt=0x531f788):
  b=mem.b();k=b+vt;out=[]
  for a,z,p in mem.regs():
    if not p&2 or z>0x40000000:continue
    for o in range(0,z,1<<24):
      try:d=mem.rd(a+o,min(1<<24,z-o))
      except Exception:break
      v=np.frombuffer(d[:len(d)//8*8],np.uint64);out+=[a+o+int(i)*8 for i in np.flatnonzero(v==k)]
  return out
if __name__=='__main__':
  for o in find():
    print(hex(o));d=mem.rd(o,0x1600)
    for i in range(16):print(i+1,d[0x2b8+i*32:0x2b8+i*32+32].hex(' '))
    print('0x4c0',d[0x4c0:0x5a0].hex(' '))
