import sys,struct,subprocess,numpy as np;sys.path.insert(0,'.')
import mem,xa
from asm import asm
b=mem.b();C=0x630fb8;buf=mem.alloc(4096);w=xa.w
T=[int(i)*4 for i in np.flatnonzero(((w&0xffc00000)==0x91400000)&(((w>>10)&0xfff)==0x6b3))]
T=[t for t in T if struct.unpack('<I',mem.rd(b+t,4))[0]==int(w[t//4]) and t not in(0x1b77108,)]
print(len(T),'處');hit=[]
for k in range(0,len(T),30):
  G=T[k:k+30];mem.wr(buf,b'\1'*64);s='\n'.join('.word %d\nstr x16,[sp,#-16]!\nldr x16,D\nstrb wzr,[x16,#%d]\nldr x16,[sp],#16\nb %#x'%(int(w[t//4]),i,t+4) for i,t in enumerate(G))+'\n.balign 8\nD: .quad %d'%buf
  mem.code(b+C,asm(C,s))
  for i,t in enumerate(G):mem.code(b+t,asm(t,'b %#x'%(C+i*24)))
  subprocess.run(['./k.sh']+sys.argv[1:]);r=mem.rd(buf,30)
  for i,t in enumerate(G):
    mem.code(b+t,struct.pack('<I',int(w[t//4])))
    if r[i]==0:hit.append((hex(t),xa.f(t//4)))
print(hit)
