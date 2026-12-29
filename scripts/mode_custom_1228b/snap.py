import mem,numpy as np
b=mem.b();g=mem.u64(b+0xc5340f8);S=mem.u64(g);T=mem.u64(mem.u64(g+8))
np.save('pool27.npy',np.frombuffer(mem.rd(S,1363*0x1278),'u1').reshape(1363,0x1278));np.save('tr27.npy',np.frombuffer(mem.rd(T,1248*0x1774),'u1').reshape(1248,0x1774))
open('x27.bin','wb').write(mem.rd(T+1248*0x1774,115*0x1774));open('tm27.bin','wb').write(mem.rd(S+0x6254e8,16*0x7a98)+mem.rd(S+0xef840c,17))
