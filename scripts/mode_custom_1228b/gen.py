import mem,struct,numpy as np,sea
b=mem.b();mem.hook();SZ=0xef8420
class Gen:
  def __init__(s):
    s.S0=sea.S();assert s.S0,"沒有季賽資料";s.buf=mem.rd(s.S0,SZ);s.S=mem.alloc(SZ);s.o=mem.alloc(0x40);s.x=mem.alloc(0x10000)
    mem.wr(s.o,struct.pack('<QQQQQ',b+mem.u64(b+0x5454f50)-b+0x10,s.S,s.x,0,0))
  def run(s,A,B,fn=0x1f28110,startzero=True):
    d=bytearray(s.buf)
    ids=[t for t,l in A+B] if 0 else None
    # 聯盟名單與球隊區塊
    L=A+B
    for i in range(16):
      p=0x6254e8+i*0x7a98
      if i<len(L):
        src=0x6254e8+(i%12)*0x7a98;d[p:p+0x7a98]=s.buf[src:src+0x7a98];d[p]=L[i];d[p+4:p+8]=struct.pack("<I",L[i]-1)
      else:d[p]=0
    d[0x69fe6a:0x69fe72]=bytes(A+[0]*(8-len(A)));d[0x69fe74:0x69fe7c]=bytes(B+[0]*(8-len(B)))
    m=[0xff]*0x11
    for i,t in enumerate(L):m[t]=i
    d[0xef840c:0xef840c+0x11]=bytes(m)
    mem.wr(s.S,bytes(d));mem.wr(s.o+0x18,b'\0'*0x20)
    r=mem.call(b+fn,s.o)
    D=np.frombuffer(mem.rd(s.S+0x69ff1a,366*0x22),'<i2').reshape(366,17);G=np.frombuffer(mem.rd(s.S+0x6a2fb8,2500*24),np.uint8).reshape(2500,24)
    return D,G
def summ(D,G,n1,n2):
  from collections import Counter
  c=Counter();farm=Counter();H=Counter();err=0;per=Counter();post=Counter()
  for d in range(366):
    seen=Counter()
    for k in range(16):
      g=int(D[d,1+k])
      if g<0:continue
      r=G[g];f=struct.unpack('<I',r[:4].tobytes())[0];h,a=int(r[4]),int(r[5])
      per[g]+=1
      if f==0:farm[h]+=1;farm[a]+=1;key=1
      elif f&8:c[h]+=1;c[a]+=1;H[h]+=1;key=0
      else:post[f]+=1;continue
      for t in(h,a):
        seen[key,t]+=1
        if seen[key,t]>1:err+=1
  return dict(reg=dict(c),home=dict(H),farm=sorted(set(farm.values())),post=dict(post),dbl=err,dup=sum(v>1 for v in per.values()),ngame=len(per),maxg=max(per,default=-1))
