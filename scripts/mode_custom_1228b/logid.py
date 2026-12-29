import mem,sys
from asm import asm
b=mem.b()
def adrp(pc,t,rd):d=((t>>12)-(pc>>12))&0x1fffff;return '.word %#x'%(0x90000000|((d&3)<<29)|((d>>2)<<5)|rd)
A=0x3f01b0
mem.code(b+A,asm(A,'''%s
ldr w10,[x9,#0x7f0]
and w11,w10,#7
add w10,w10,#1
str w10,[x9,#0x7f0]
add x9,x9,w11,uxtw #3
str w2,[x9,#0x7f8]
cbz x3,L1
ldrb w10,[x3,#0x31c]
str w10,[x9,#0x7fc]
b 0x2b71354
L1:
b 0x2b71370'''%adrp(A,0x11336000,9)));mem.code(b+0x2b71350,asm(0x2b71350,'b %#x'%A))
A=0x2e68d04
mem.code(b+A,asm(A,'%s\nstr w0,[x9,#0x248]\nmov w8,#0x10\nb 0x2e68c2c'%adrp(A,0x11333000,9)));mem.code(b+0x2e68c28,asm(0x2e68c28,'b %#x'%A));print('記錄已掛')
