import numpy as np,re,struct
P='/Volumes/威中Mac/實況野球2026/模式測試/mac/main.patched.bin'
b=open(P,'rb').read()
import itertools
for seq in([25,24,24,21,20,20,18,17,17],[25,21,18],[25,24,24],[21,20,20],[18,17,17],[25,24]):
  for sz,fm in((1,'B'),(2,'<H'),(4,'<I')):
    p=b''.join(struct.pack(fm,x) for x in seq)
    if len(p)<4:continue
    r=[hex(m.start()) for m in re.finditer(re.escape(p),b)]
    if 0<len(r)<15:print(seq,sz,r)
f=np.frombuffer(b[:0x2e84000],'<u4')
mz=(f&0xffe00000)==0x52800000;imm=(f>>5)&0xffff
S=[np.nonzero(mz&(imm==v))[0]*4 for v in(0x19,0x18,0x15,0x14,0x12,0x11)]
w=0x60
for x in range(0x1500000,0x2800000,0x20):pass
h=np.zeros((6,len(f)//8+16),bool)
for i,s in enumerate(S):
  for k in range(6):h[i,s//32+k]=1
z=np.nonzero(h.sum(0)>=5)[0]*32
print([hex(x) for x in z if 0x1500000<=x<0x2800000][:80])
