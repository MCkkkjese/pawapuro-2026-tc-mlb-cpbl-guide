# 找 base+大位移 之後以 stride 索引的陣列： (位移, 步幅) 次數
from sfun import w,st
from collections import Counter,defaultdict
W=w.tolist();n=len(W);C=Counter();L=defaultdict(list)
starts=set((st).tolist());K={};B={}
for i in range(n):
  if i in starts:K={};B={}
  x=W[i];d=x&31
  if x&0x7f800000==0x52800000:K[d]=(x>>5&0xffff)<<(16*(x>>21&3));B.pop(d,None);continue
  if x&0x7f800000==0x72800000:
    s=16*(x>>21&3)
    if d in K:K[d]=K[d]&~(0xffff<<s)|(x>>5&0xffff)<<s
    continue
  if x&0x7f000000==0x11000000: # add imm
    b=x>>5&31;im=(x>>10&0xfff)<<(12 if x>>22&1 else 0)
    if x>>31:
      if b in B:B[d]=B[b]+im
      elif im>=0x100000:B[d]=im
      else:B.pop(d,None)
      K.pop(d,None)
    else:K.pop(d,None);B.pop(d,None)
    continue
  if x&0x7f200000==0x0b000000 and x>>31: # add reg
    a=x>>5&31;m=x>>16&31;sh=x>>10&63
    r=None
    if m in K and K[m]>=0x100000 and sh==0:r=K[m]+B.get(a,0)
    elif a in K and K[a]>=0x100000 and sh==0:r=K[a]+B.get(m,0)
    elif a in B and m not in K:
      C[(B[a],1<<sh)]+=1;L[(B[a],1<<sh)].append(hex(i*4));r=None
    elif m in B and sh==0 and a not in K:C[(B[m],1)]+=1;L[(B[m],1)].append(hex(i*4))
    B.pop(d,None);K.pop(d,None)
    if r:B[d]=r
    continue
  if x&0x7f200000==0x0b200000 and x>>31: # add ext
    a=x>>5&31;sh=x>>10&7
    if a in B:C[(B[a],1<<sh)]+=1;L[(B[a],1<<sh)].append(hex(i*4))
    B.pop(d,None);K.pop(d,None);continue
  if x&0x7f000000==0x1b000000 and x>>31 and not x&0x8000: # madd/umaddl/smaddl
    a=x>>10&31;m=x>>16&31;nn=x>>5&31;s=K.get(m,K.get(nn))
    if a in B and s:C[(B[a],s)]+=1;L[(B[a],s)].append(hex(i*4))
    B.pop(d,None);K.pop(d,None);continue
  if x>>26==0x25:
    for r in range(19):K.pop(r,None);B.pop(r,None)
    continue
  if x&0x3b200c00==0x38200800: # ldr/str reg offset
    m=x>>16&31;a=x>>5&31;sz=1<<(x>>30) if x>>12&1 else 1
    if m in K and a in B and K[m]<0x100000:pass
    elif a in B:C[(B[a],sz)]+=1;L[(B[a],sz)].append(hex(i*4))
    elif m in K and K[m]>=0x100000:C[(K[m],-1)]+=1;L[(K[m],-1)].append(hex(i*4))
    if x>>22&3 in(1,2,3):K.pop(d,None);B.pop(d,None)
    continue
  # 其他寫 d 的指令
  if x&0x3b000000==0x39000000:
    if x>>22&3:K.pop(d,None);B.pop(d,None)
    continue
  if x&0x7fe0ffe0==0x2a0003e0:
    m=x>>16&31;K.pop(d,None);B.pop(d,None)
    if m in K:K[d]=K[m]
    if m in B:B[d]=B[m]
    continue
  if x&0x3a000000==0x28000000: continue
  if x&0x7c000000 in(0x14000000,0x54000000,0x34000000):continue
  K.pop(d,None);B.pop(d,None)
import pickle;pickle.dump((C,dict(L)),open('arr.pkl','wb'))
if __name__=='__main__':
  for k,v in sorted(C.items()):
    if 0x69fe00<=k[0]<0xef8440 and k[1]>1 and v>=2:print(hex(k[0]),hex(k[1]),v,L[k][0],end='; ')
