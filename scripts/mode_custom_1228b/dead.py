import numpy as np,xa
b=open('/Volumes/威中Mac/實況野球2026/模式測試/mac/main.patched.bin','rb').read()
a=np.asarray(xa.w);N=0x2ea0000//4;w=np.frombuffer(b,'<u4',N);i=np.arange(N)
op=w>>26;im=(w&0x3ffffff).astype(np.int64);im=np.where(im&0x2000000,im-0x4000000,im)
T=set((i+im)[(op==5)|(op==0x25)].tolist())
m=((w>>24)==0x54)|(((w>>25)&0x3f)==0x1a);im=((w>>5)&0x7ffff).astype(np.int64);im=np.where(im&0x40000,im-0x80000,im);T|=set((i+im)[m].tolist())
m=((w>>25)&0x3f)==0x1b;im=((w>>5)&0x3fff).astype(np.int64);im=np.where(im&0x2000,im-0x4000,im);T|=set((i+im)[m].tolist())
Z=[(0x1f2abd0,0x90),(0x1c8b104,0x70),(0x1c84628,0x58),(0x1c880cc,60),(0x1c8af90,56),(0x1c84b60,52),(0x1c84b00,52),(0x1c87fb4,48),(0x1c8730c,48),(0x1c84084,48)]
import runpy,sys
sys.path[:0]=['t30']
for z,l in Z:
  # 只看區外跳進來的
  src=[hex(int(k)*4) for k in i[(op==5)|(op==0x25)|((w>>24)==0x54)|(((w>>25)&0x3f)==0x1a)] if 0]
  h=[hex(t*4) for t in range(z//4,(z+l)//4) if t in T]
  im=(w&0x3ffffff).astype(np.int64);im=np.where(im&0x2000000,im-0x4000000,im)
  s=[(hex(int(k)*4),hex(int(k+im[k])*4)) for k in np.flatnonzero((op==5)|(op==0x25)) if z<=(k+im[k])*4<z+l and k*4>=0x2e83740]
  print(hex(z),s[:4])
