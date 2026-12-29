import mem,sys,struct
from asm import asm
b=mem.b();A=0x3f82e0
# 0x3f82e0 起空間若未使用：記錄 x0,x19 到 0x11333fe0
if sys.argv[1]=='set':
  d=((0x11333000>>12)-(A>>12))&0x1fffff;ad=0x90000000|((d&3)<<29)|((d>>2)<<5)|9
  c=asm(A,'.word %#x\nadd x9,x9,#0xfd0\nstr x0,[x9]\nstr x19,[x9,#8]\nldr w10,[x9,#0x10]\nadd w10,w10,#1\nstr w10,[x9,#0x10]\ncbz x0,L1\nmov x8,#0x101010101010101\nb 0x3ed9b8\nL1: b 0x3ed9d0'%ad)
  mem.code(b+A,c);mem.wr(b+0x11333fd0,b'\0'*24);mem.code(b+0x3ed9b0,asm(0x3ed9b0,'b %#x'%A))
else:
  o=struct.unpack('<QQI',mem.rd(b+0x11333fd0,20));print([hex(v) for v in o]);
  if o[1]:print(mem.rd(o[1]+0x800,32).hex(' '))
