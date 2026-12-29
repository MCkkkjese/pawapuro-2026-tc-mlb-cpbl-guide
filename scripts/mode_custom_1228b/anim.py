import sys,struct,subprocess;sys.path.insert(0,'.')
import mem;from asm import asm
b=mem.b();C=0x630fb8;buf=mem.alloc(4096);a=0x1b9edd8;o=mem.rd(b+a,4)
mem.code(b+C,asm(C,'ldr x16,D\nstr x0,[x16]\nstr x19,[x16,#8]\nb 0x2dc4304\n.balign 8\nD: .quad %d'%buf));mem.wr(buf,b'\0'*16)
mem.code(b+a,asm(a,'bl %#x'%C))
subprocess.run(['./k.sh']+sys.argv[1:])
mem.code(b+a,o);x=mem.u64(buf);print(hex(x))
if x:
  d=mem.u64(x+0x178);h=mem.rd(d,0x40);print(struct.unpack('<16I',h));open('anim.bin','wb').write(mem.rd(d,0x4000));print(mem.rd(d,64).hex())
