# tree.py 函式 深度：呼叫樹引用的 S 欄位（movz/movk 與 add lsl12）
import numpy as np,sys
from sfun import st,w
E=0x2e83740;F=st*4
def fn(a):
  i=np.searchsorted(st,a//4,'right')-1;return int(F[i]),int(F[i+1]) if i+1<len(F) else E
def scan(lo,hi):
  o=set();c=set();reg={}
  for p in range(lo,min(hi,E),4):
    x=int(w[p//4])
    if x>>26==0x25:
      t=x&0x3ffffff;t=t-(1<<26) if t>>25 else t;c.add(p+4*t)
    rd=x&31
    if x&0xffe00000==0x52800000:reg[rd]=x>>5&0xffff
    elif x&0xffe00000==0x72a00000 and rd in reg:o.add((x>>5&0xffff)<<16|reg[rd]&0xffff)
    elif x&0xffc00000==0x91400000:reg['l',rd]=(x>>10&0xfff)<<12;o.add(reg['l',rd])
    elif x&0xffc00000==0x91000000 and ('l',x>>5&31) in reg:o.add(reg['l',x>>5&31]+(x>>10&0xfff));
  return o,c
def tree(a,D):
  seen={};q=[(a,0)]
  while q:
    a,d=q.pop(0)
    if a>=E or a<0:continue
    f=fn(a)[0]
    if f in seen:continue
    o,c=scan(*fn(a));seen[f]=(d,o)
    if d<D:q+=[(x,d+1) for x in c]
  return seen
if __name__=='__main__':
  s=tree(int(sys.argv[1],16),int(sys.argv[2]));al={}
  for f,(d,o) in s.items():
    for v in o:
      if 0x69fe60<=v<0x8b0000:al.setdefault(v,set()).add(hex(f))
  print(len(s))
  for v in sorted(al):print(hex(v),*sorted(al[v])[:3],end='; ')
