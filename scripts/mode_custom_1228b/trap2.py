import sys;sys.path.insert(0,'.')
import mem;from asm import asm
b=mem.b();buf=mem.alloc(256);open('trap2.buf','w').write(str(buf));C=0x630fb8
mem.code(b+C,asm(C,'''ldr x16,D
stp x19,x20,[x16]
stp x21,x22,[x16,#16]
stp x23,x24,[x16,#32]
stp x25,x28,[x16,#48]
ldr x17,[sp,#0x48]
stp x17,x29,[x16,#64]
W: wfe
b W
nop
D: .quad %d'''%buf));mem.code(b+0x1b6dcac,asm(0x1b6dcac,'b %#x'%C));print('攔截2')
