import mem,struct
b=mem.b();q=lambda a:struct.unpack('<Q',mem.rd(a,8))[0]
g=q(b+0xc5340f8);S,D,o=q(g),q(g+8),q(g+16)
print('難度',mem.rd(o+0x44,4).hex(),'隊4',mem.rd(o+0x2b8+4*0x10c+0xa,30).hex(' '),'使用者槽',mem.rd(S+0x69fea4,1)[0])
print([hex(mem.u32(S+0x6254e8+i*0x7a98+4)) for i in range(16)])
