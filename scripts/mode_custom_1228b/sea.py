import mem,sys,struct,numpy as np
from collections import Counter
def S():
  p=mem.u64(mem.u64(mem.b()+0x5453b90));return mem.u64(p)
def info(full=1):
  s=S();h=mem.rd(s+0x69fe60,0xc0);print('S',hex(s),'lists',h[8:0x20].hex(' '))
  ids=[mem.u8(s+0x6254e8+i*0x7a98) for i in range(16)];print('teams',[hex(i) for i in ids])
  print('start',mem.rd(s+0x69ff08,16).hex(' '))
  D=np.frombuffer(mem.rd(s+0x69ff1a,366*0x22),'<i2').reshape(366,17);G=np.frombuffer(mem.rd(s+0x6a2fb8,2500*24),np.uint8).reshape(2500,24)
  return s,D,G
if __name__=='__main__':
  s,D,G=info()
  for d in list(range(0,12))+[60,61,62,63,64,65,66]:print(d,hex(int(D[d][0])&0xffff),D[d][1:])
  for i in range(4):print(G[i].tobytes().hex(' '))
  u=D[:,1:];print('used games',(u>=0).sum(0),'max',u.max(),'days',(u>=0).any(1).sum())
