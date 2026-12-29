import numpy as np
f=np.fromfile('/Volumes/威中Mac/實況野球2026/模式測試/mac/main.patched.bin','<u4',count=0x2e84000//4)
mz=(f&0xffe00000)==0x52800000;imm=(f>>5)&0xffff
S=[set((np.nonzero(mz&(imm==v))[0]*4//0x100).tolist()) for v in(0x19,0x14,0x15,0x12,0x11)]
for x in range(0x15000,0x28000):
  if sum(any(y in q for y in(x,x+1)) for q in S)>=5:print(hex(x*256),end=' ')
