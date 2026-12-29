import mem
from asm import asm
b=mem.b();A=0x2e68ce0
def adrp(pc,t,rd):d=((t>>12)-(pc>>12))&0x1fffff;return '.word %#x'%(0x90000000|((d&3)<<29)|((d>>2)<<5)|rd)
c=asm(A,'%s\nadd w10,w0,#0x100\nstr w10,[x9,#0x248]\nmov w19,w0\nret'%adrp(A,0x11333000,9));mem.code(b+A,c);mem.code(b+0x2ab8bf8,asm(0x2ab8bf8,'bl 0x2e68ce0'));print('ok')
A=0x2e68cf8;c=asm(A,'%s\nstr w0,[x9,#0x24c]\nmov w0,w8\nb 0x2e68cd8'%adrp(A,0x11333000,9));mem.code(b+A,c);mem.code(b+0x2e68cd4,asm(0x2e68cd4,'b 0x2e68cf8'))
