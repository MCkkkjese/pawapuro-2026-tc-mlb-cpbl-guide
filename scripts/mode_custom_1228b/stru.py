import numpy as np
from collections import Counter
b=open('/Volumes/威中Mac/本地switch/games/2026-2027/image/mac/main.patched.bin','rb').read();w=np.frombuffer(b,'<u4',0x2e83740//4);pc=np.arange(len(w))*4
# mov w?,#0x7a98（球隊大小）與 movk #0x62/#0x69,lsl16（季賽大區塊位移）
def movz(v):return np.flatnonzero((w&0xffffffe0)==(0x52800000|v<<5))
def movk(v):return np.flatnonzero((w&0xffffffe0)==(0x72a00000|v<<5))
T=movz(0x7a98);print('球隊大小 0x7a98 引用',len(T))
near=Counter()
for i in T:
  for j in range(i-40,i+60):
    x=int(w[j])
    if x&0x7f80001f==0x7100001f:near[(x>>10)&0xfff]+=1
print('附近比較值',near.most_common(12))
for lo in(0x54e8,0xfe60,0x575c,0x57b4):print(hex(lo),len(movz(lo)))
f=[int(i*4) for i in T];print('分佈',Counter(x>>16 for x in f).most_common(25))
