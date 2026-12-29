import sys,struct;sys.path.insert(0,'.')
import mem,json
from asm import asm
b=mem.b()
C=0x630fb8
def on():
  buf=mem.alloc(0x8000);json.dump(buf,open('ulog2.json','w'))
  old=mem.rd(b+0x2798350,4)
  s='''
  ldr x16,L; ldr x17,[x16]; cmp x17,#500; b.hs O; add x17,x17,#1; str x17,[x16]; add x16,x16,x17,lsl #6
  str x1,[x16]; str x30,[x16,#8]; ldr x17,[x29,#8]; str x17,[x16,#16]; ldr x17,[x29]; str x17,[x16,#56]; ldr x17,[x17,#8]; str x17,[x16,#24]
  ldr x17,[x16,#56]; ldr x17,[x17]; ldr x17,[x17,#8]; str x17,[x16,#32]
  O: .word %d; b 0x2798354; nop
  L: .quad %d'''%(struct.unpack('<I',old)[0],buf)
  for k in range(2):
    try:c=asm(C+4*k,s)
    except Exception as e:print(e);continue
    mem.code(b+C+4*k,c);mem.code(b+0x2798350,asm(0x2798350,'b %#x'%(C+4*k)));print('掛上',old.hex());break
def show():
  buf=json.load(open('ulog2.json'));n=mem.u64(buf);seen=[]
  for i in range(1,n+1):
    r=struct.unpack('<8Q',mem.rd(buf+i*64,64));t=(r[0]&0xffffffff,)+tuple(hex(q-b) for q in r[1:5])
    if t not in seen:seen.append(t)
  print(n);[print(t) for t in seen]
on() if sys.argv[1]=='on' else show()
