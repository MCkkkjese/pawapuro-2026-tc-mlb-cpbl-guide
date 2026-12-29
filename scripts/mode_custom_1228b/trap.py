import mem,asm,struct
b=mem.b();T=mem.alloc(4096);mem.wr(T,bytes(4096));print(hex(T))
open('trap.txt','w').write(str(T))
C=0x3ef100
mem.code(b+C,asm.asm(C,'''ldr w28,[x21,#0x20]
cmp w28,#12
b.lo L_ok
ldr x9,L_q
ldr x10,[x9]
add x11,x10,#1
str x11,[x9]
and x10,x10,#31
add x9,x9,x10,lsl #6
add x9,x9,#64
str x21,[x9]
str x20,[x9,#8]
ldr x10,[x29,#0x58]
str x10,[x9,#16]
add x10,x10,#0x171
ldr x10,[x10]
str x10,[x9,#24]
str x25,[x9,#32]
ldr x10,[x21,#0x10]
str x10,[x9,#40]
b 0x2dcefe0
L_ok: b 0x2dcf004
L_q: .quad %d'''%T))
mem.code(b+0x2dcf000,asm.asm(0x2dcf000,'b %#x'%C))
