# 記錄多個函式入口：(哪個, x0,x1,x2,lr,上層lr)
import mem,asm,struct,sys
b=mem.b()
F=[0x2bf5aa0,0x2bf5900,0xc6f7cc]
if sys.argv[1]=='on':
  T=mem.alloc(1<<20);mem.wr(T,bytes(1<<16));open('lg.txt','w').write(str(T));g=open('/Volumes/威中Mac/實況野球2026/模式測試/mac/main.patched.bin','rb')
  C=0x3ef200
  for n,a in enumerate(F):
    g.seek(a);w=struct.unpack('<I',g.read(4))[0]
    if (w&0x9f000000)==0x90000000 or w&0x7c000000==0x14000000:print('skip',hex(a));continue
    s=asm.asm(C,'''ldr x16,L_q
ldr x17,[x16]
add x17,x17,#1
str x17,[x16]
and x17,x17,#8191
add x16,x16,x17,lsl #6
mov x17,#%d
str x17,[x16]
stp x0,x1,[x16,#8]
stp x2,x30,[x16,#24]
ldr x17,[x29,#8]
str x17,[x16,#40]
.long %d
b %#x
L_q: .quad %d'''%(n,w,a+4,T));mem.code(b+C,s);mem.code(b+a,asm.asm(a,'b %#x'%C));C+=len(s)+15&~15
else:
  T=int(open('lg.txt').read());n=mem.u64(T);print(n)
  from collections import OrderedDict
  o=OrderedDict()
  for i in range(max(1,n-60000),n+1):
    v=struct.unpack('<6Q',mem.rd(T+(i&8191)*64,48));k=(hex(F[v[0]]),hex(v[1]&0xffffffff),hex(v[2]&0xffffffff),hex(v[4]-b),hex(v[5]-b) if 0<v[5]-b<0x3000000 else '-');o[k]=o.get(k,0)+1
  for k,c in o.items():print(c,*k)
