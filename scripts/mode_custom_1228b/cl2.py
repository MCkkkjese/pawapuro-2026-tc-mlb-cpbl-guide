import numpy as np
from collections import defaultdict
P='/Volumes/威中Mac/實況野球2026/模式測試/mac/main.patched.bin'
f=np.fromfile(P,'<u4',count=0x2e84000//4)
im=(f>>10)&0xfff
c=np.nonzero(((f&0x7f80001f)==0x7100001f)&(im==0x9c4))[0]*4
m=np.nonzero(((f&0x7fe00000)==0x52800000)&(((f>>5)&0xffff)==0x9c4))[0]*4
a=sorted(set(c.tolist()+m.tolist()))
# 分函式：以前一個 stp x29 / 前一個 ret 界定
ret=np.nonzero((f==0xd65f03c0))[0]*4
F=defaultdict(int)
for x in a:F[int(ret[np.searchsorted(ret,x)-1])+4]+=1
print(len(a),len(F));print(' '.join('%x:%d'%k for k in sorted(F.items())))
