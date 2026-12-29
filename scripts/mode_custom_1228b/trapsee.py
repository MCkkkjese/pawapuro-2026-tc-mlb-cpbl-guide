import sys;sys.path[:0]=['t30','.']
import mem,struct,st
buf=int(open('trap.buf').read());x0,x1,x2=struct.unpack('<3Q',mem.rd(buf,24));print(hex(x0),hex(x1),x2)
n0=struct.unpack('<I',mem.rd(buf+64,4))[0];base=mem.b();print('換日紀錄',n0)
from collections import Counter
C=Counter();seq=[]
for i in range(max(0,n0-128),n0):
  q=struct.unpack('<16I',mem.rd(buf+128+(i&127)*64,64));k=(q[0],)+tuple(hex((v-base)&0xffffffff) for v in q[1:14] if v);C[k]+=1;seq.append(q[0])
print(''.join(map(str,seq)))
for k,n in C.most_common():print(n,*k)
S,T,X,x=st.load();print('日',struct.unpack('<H',mem.rd(S+0x69ff18,2))[0],'page',x[4],'st',list(x[8:25]),'xt',list(x[25:39]))
if x1:
  g=mem.rd(x1,0x3400);print('頭',g[:0x40].hex(' ',4))
  for t in range(2):
    a=t*0x11d8;ix=struct.unpack_from('<i',g,a+0xf4c)[0];print('隊',t,'旗',g[a+0xf20],'投手格',ix)
    for i in range(27):
      e=g[a+0xf78+i*0x90:][:0x90];p=struct.unpack_from('<Q',e)[0]
      if p:
        try:q=mem.rd(p,0x60);print(i,hex(p),q[:24].split(b'\0')[0].decode('utf8','replace'),e[8:40].hex(' ',4))
        except Exception as z:print(i,hex(p),z)
