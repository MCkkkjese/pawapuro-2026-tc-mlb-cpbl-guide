# 找「對球員大小 0x1278 走訪」且含大量存零（wzr/xzr，位移 0x1c0~0x480）的函式
import xa,numpy as np
from callers import head,callers
w=np.asarray(xa.w[:0x2ec0000//4]).astype(np.int64);n=np.arange(len(w))
out={}
def add(mask,sc):
  i=n[mask];o=((w[i]>>10)&0xfff)*sc
  for k,v in zip(i,o):
    if 0x1c0<=v<0x480 and 0x1500000<=k*4<0x2400000:out.setdefault(int(k)*4,set()).add(int(v))
t=w&0x1f
add(((w&0xffc00000)==0x39000000)&(t==31),1);add(((w&0xffc00000)==0x79000000)&(t==31),2)
add(((w&0xffc00000)==0xb9000000)&(t==31),4);add(((w&0xffc00000)==0xf9000000)&(t==31),8);add(((w&0xffc00000)==0x3d800000),16)
f={}
for b,s in out.items():
  if 1:
    h=head(b);f.setdefault(h,set()).update(s)
for h,s in sorted(f.items(),key=lambda x:-len(x[1]))[:45]:print(hex(h),len(s),[hex(x) for x in sorted(s)][:14],[(hex(c),hex(head(abs(c)))) for c in callers(h)][:4])
