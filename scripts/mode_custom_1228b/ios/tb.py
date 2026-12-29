import sys;sys.path.insert(0,'.')
import mem
b=mem.b();S=mem.u64(mem.u64(b+0xc5340f8));T=mem.u64(mem.u64(b+0x5453b90)) if 0 else 0
r=mem.rd(S+0x6b3ca4,0x1d0)
print('A',[(r[i*14],r[i*14+1]) for i in range(16)]);print('B',[(r[0xe0+i*14],r[0xe0+i*14+1]) for i in range(16)]);print('C',list(r[0x1c0:0x1d0]))
