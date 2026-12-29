import sys,struct;sys.path.insert(0,'.')
import mem,json
from asm import asm
b=mem.b();C=0x630fb8;A=int(sys.argv[2],16) if len(sys.argv)>2 else 0
if sys.argv[1]=='on':
  buf=mem.alloc(0x8000);json.dump(buf,open('ulog3.json','w'));assert mem.rd(b+A,4)==bytes.fromhex('00013fd6')
  s='''ldr x16,L; ldr x17,[x16]; cmp x17,#500; b.hs O; add x17,x17,#1; str x17,[x16]; add x16,x16,x17,lsl #5; stp x0,x8,[x16]; str x1,[x16,#16]
  O: br x8
  nop
  L: .quad %d'''%buf
  for k in range(2):
    try:c=asm(C+4*k,s)
    except Exception as e:continue
    mem.code(b+C+4*k,c);mem.code(b+A,asm(A,'bl %#x'%(C+4*k)));break
else:
  buf=json.load(open('ulog3.json'));n=mem.u64(buf)
  for i in range(1,min(n,24)+1):
    r=struct.unpack('<4Q',mem.rd(buf+i*32,32));print(hex(r[0]),hex(r[1]-b),r[2]&0xffffffff)
  if n:
    o=struct.unpack_from('<Q',mem.rd(buf+32,8))[0];d=mem.rd(o,0x260);print('vt',hex(mem.u64(o)-b))
    for i in range(0,0x260,32):print(hex(i),d[i:i+32].hex(' ',4))
  if A:mem.code(b+A,bytes.fromhex('00013fd6'))
