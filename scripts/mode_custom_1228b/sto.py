# 找寫入球員結構特定偏移的函式
import sys;sys.path.insert(0,'.')
import numpy as np,xa,collections
w=xa.w;st=np.asarray(xa.st);n=len(w)
off={0x1d4,0x1d8,0x1dc,0x2cc,0x340,0x390,0x398,0x39c,0x3ac,0x3b0,0x3c8,0x3d6,0x3e5,0x3e8,0xc7d,0xc82,0xde4,0xde8,0xe30,0xe5a,0xe5c,0xe5e,0x8b0,0x5fc,0x8c8,0xc5c,0xc5e}
F=collections.defaultdict(set);wh=collections.defaultdict(list)
k=w.astype(np.uint32);idx=np.nonzero(((k>>24)&0x3f)==0x39)[0]  # unsigned imm ls (int)
for m,s in((0x39000000,0),(0x79000000,1),(0xb9000000,2),(0xf9000000,3),(0x3d800000,4),(0x3d000000,None)):
  if s is None:continue
  q=np.nonzero((k&0xffc00000)==m)[0]
  im=((k[q]>>10)&0xfff).astype(int)<<s
  for a,o in zip(q,im):
    if o in off:
      f=int(st[np.searchsorted(st,a,'right')-1]);F[f].add(o);wh[f].append(a)
# add imm
q=np.nonzero((k&0xffc00000)==0x91000000)[0];im=((k[q]>>10)&0xfff).astype(int)
for a,o in zip(q,im):
  if o in off:
    f=int(st[np.searchsorted(st,a,'right')-1]);F[f].add(o)
for f,s in sorted(F.items(),key=lambda t:-len(t[1]))[:25]:print(hex(f*4),len(s),[hex(v) for v in sorted(s)])
print('--- 寫 0xc7d 與 0xe5a')
for f,s in F.items():
  if 0xc7d in s or 0xe5a in s:print(hex(f*4),[hex(v) for v in sorted(s)])
