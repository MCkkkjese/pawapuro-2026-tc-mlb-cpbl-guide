# 從 ldrb wI,[S+id, 0xef840c] 起追索引 → 乘哪個步幅、加在哪個基底
from sfun import w,st
from collections import Counter,defaultdict
W=w.tolist();n=len(W);C=Counter();L=defaultdict(list)
starts=set(st.tolist());K={};B={};T=set()
def kill(d):K.pop(d,None);B.pop(d,None);T.discard(d);M.pop(d,None)
M={} # reg-> stride (索引*stride)
for i in range(n):
  if i in starts:K={};B={};T=set();M={}
  x=W[i];d=x&31;a=x>>5&31;m=x>>16&31
  if x&0x7f800000==0x52800000:kill(d);K[d]=(x>>5&0xffff)<<(16*(x>>21&3));continue
  if x&0x7f800000==0x72800000:
    s=16*(x>>21&3)
    if d in K:K[d]=K[d]&~(0xffff<<s)|(x>>5&0xffff)<<s
    continue
  if x&0x3fe00c00==0x38600800 and x>>30==0: # ldrb w,[x,x]
    k=K.get(m,-1)
    if k in(0xef840c,0xef840c) or K.get(a)==0xef840c or B.get(a)==0xef840c or B.get(m)==0xef840c:kill(d);T.add(d);continue
    if m in T and a in B:C[(B[a],1)]+=1;L[(B[a],1)].append(i*4)
    kill(d);continue
  if x&0xffc00000==0x39400000: # ldrb imm
    if B.get(a,0)+(x>>10&0xfff) in(0xef840c,):kill(d);T.add(d);continue
    kill(d);continue
  if x&0x7f000000==0x11000000:
    im=(x>>10&0xfff)<<(12 if x>>22&1 else 0);b=B.get(a);t=a in T;mm=M.get(a)
    if d==31:continue
    kill(d)
    if x>>31:
      if b is not None:B[d]=b+im
      elif im>=0x100000:B[d]=im
      if mm:M[d]=(mm[0],(mm[1] or 0)+im)
    continue
  if x&0x7f200000==0x0b000000:
    sh=x>>10&63;r=None
    if x>>31:
      if m in K and K[m]>=0x100000 and sh==0:r=K[m]+B.get(a,0)
      elif a in K and K[a]>=0x100000 and sh==0:r=K[a]+B.get(m,0)
      elif a in B and m in T:C[(B[a],1<<sh)]+=1;L[(B[a],1<<sh)].append(i*4)
      elif a in B and m in M:C[(B[a],M[m][0]<<sh)]+=1;L[(B[a],M[m][0]<<sh)].append(i*4)
      elif m in B and a in M:C[(B[m],M[a][0])]+=1;L[(B[m],M[a][0])].append(i*4)
    t=(a in T and m in T)
    kill(d)
    if r:B[d]=r
    if t:M[d]=(1+(1<<sh),0)
    continue
  if x&0x7f200000==0x0b200000:
    sh=x>>10&7
    if a in B and m in T:C[(B[a],1<<sh)]+=1;L[(B[a],1<<sh)].append(i*4)
    kill(d);continue
  if x&0x7f000000==0x1b000000:
    ra=x>>10&31;nn=a
    if (m in T or nn in T):
      s=K.get(m,K.get(nn))
      if s:
        if ra in B:C[(B[ra],s)]+=1;L[(B[ra],s)].append(i*4);kill(d);continue
        kill(d);M[d]=(s,0)
        if ra!=31:C[('?',s)]+=1;L[('?',s)].append(i*4)
        continue
    kill(d);continue
  if x&0x3b200c00==0x38200800:
    sz=1<<(x>>30)
    if m in T and a in B:C[(B[a],sz if x>>12&1 else 1)]+=1;L[(B[a],sz if x>>12&1 else 1)].append(i*4)
    if x>>22&3:kill(d)
    continue
  if x&0x3b000000==0x39000000:
    if x>>22&3:kill(d)
    continue
  if x&0x7fe0ffe0==0x2a0003e0:
    t=m in T;k=K.get(m);b=B.get(m);mm=M.get(m);kill(d)
    if t:T.add(d)
    if k is not None:K[d]=k
    if b is not None:B[d]=b
    if mm:M[d]=mm
    continue
  if x&0x7fe00000==0x0a000000 or x&0x7f800000==0x12000000: # and
    t=a in T;kill(d)
    if t:T.add(d)
    continue
  if x&0x7f800000==0x53000000: # ubfm lsl/uxtb
    t=a in T;kill(d)
    imms=x>>10&63;immr=x>>16&63
    if t:
      if immr==0:T.add(d)
      else:M[d]=(1<<((32-immr)&31),0)
    continue
  if x>>26==0x25:
    for r in range(19):kill(r)
    continue
  if x&0x3a000000==0x28000000 or x&0x7c000000 in(0x14000000,0x54000000,0x34000000):continue
  kill(d)
for k,v in sorted(C.items(),key=lambda t:(str(type(t[0][0])),t[0])):print(hex(k[0]) if k[0]!='?' else '?',hex(k[1]),v,hex(L[k][0]),end='; ')
