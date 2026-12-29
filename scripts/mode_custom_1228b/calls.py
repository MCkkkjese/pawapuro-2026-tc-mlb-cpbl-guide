# calls.py lo hi : 列出 bl 與 S 大位移 (movk/add lsl12) 簡表
import sys
from sfun import w
lo,hi=int(sys.argv[1],16),int(sys.argv[2],16);o=[];R={}
for a in range(lo,hi,4):
  x=int(w[a//4])
  if x>>26==0x25:
    t=x&0x3ffffff;t=t-(1<<26) if t>>25 else t;o.append('%x:bl %x'%(a,a+t*4))
  elif x&0x7f800000==0x52800000:R[x&31]=(x>>5&0xffff)<<(16*(x>>21&3))
  elif x&0x7f800000==0x72800000:
    r=x&31;v=(R.get(r,0)&0xffff)|((x>>5&0xffff)<<16)
    if 0x62<=(v>>16)<=0xef:o.append('%x:S+%x'%(a,v))
  elif x&0xffc00000==0x91400000 and (x>>10&0xfff)>=0x625:
    r=x&31;v=(x>>10&0xfff)<<12;y=int(w[a//4+1])
    if y&0xffc00000==0x91000000 and (y>>5&31)==r:v+=y>>10&0xfff
    o.append('%x:S+%x'%(a,v))
  elif x==0xd65f03c0:o.append('%x:RET'%a)
p=None;q=[]
for s in o:
  k=s.split(':')[1]
  if k!=p:q.append(s)
  p=k
print(' | '.join(q))
