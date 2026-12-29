import mem,sys,os
g=mem.u64(mem.b()+0xc5340f8);d=mem.rd(mem.u64(g+0x10),0x1600)
if os.path.exists('opt.bin') and 'new' not in sys.argv:
  o=open('opt.bin','rb').read();print([(hex(i),o[i],d[i]) for i in range(0x1600) if o[i]!=d[i]][:40])
open('opt.bin','wb').write(d)
