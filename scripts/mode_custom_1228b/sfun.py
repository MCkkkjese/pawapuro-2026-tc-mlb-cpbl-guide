# 每個函式引用了多少個不同的 S 欄位
import numpy as np
from collections import defaultdict
b=open('/Volumes/威中Mac/實況野球2026/模式測試/mac/main.patched.bin','rb').read();w=np.frombuffer(b,'<u4',0x2e83740//4)
hi=(w&0xffe00000)==0x72a00000;h=((w>>5)&0xffff).astype(int);rd=w&31;lo=(w&0xffe00000)==0x52800000
# 函式起點：stp x29,x30,[sp,#..] 或 sub sp 前一個是 ret/b/udf
prev=np.concatenate([[0],w[:-1]]);isend=(prev==0xd65f03c0)|(prev==0)|((prev&0xfc000000)==0x14000000)|((prev&0xfffffc1f)==0xd61f0000)
st=np.flatnonzero(isend&(((w&0xffc003ff)==0xd10003ff)|((w&0xffc07fff)==0xa9807bfd)|((w&0xffc003e0)==0xa98003e0)|((w&0xffe003e0)==0xf81003e0)|((w&0xffc003e0)==0xa9a003e0)))
F=defaultdict(set)
for d in range(1,8):
  k=np.flatnonzero(lo[:-d]&hi[d:]&(rd[:-d]==rd[d:]))
  for i in k:
    v=(int(h[i+d])<<16)|int(h[i])
    if 0x69fe60<=v<0x8b0000:F[int(st[np.searchsorted(st,i,'right')-1])*4].add(v)
if __name__=='__main__':
  for f,s in sorted(F.items(),key=lambda t:-len(t[1]))[:28]:print(hex(f),len(s),hex(min(s)),hex(max(s)),sorted(hex(x) for x in s)[:6])
