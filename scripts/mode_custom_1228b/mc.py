import mem,struct
b=mem.b();q=mem.u64
s=q(b+0x6726938);print(hex(s))
for i in range(4):
  r=mem.rd(s+0x40+i*0x580,0x580);print(i,struct.unpack_from('<4H',r,0x118),r[0x52c:0x580].hex(),r[168:180].hex())
a=q(s+0x1bc0);print('cur',hex(a-s) if a else 0);r=mem.rd(a,0x580);print(struct.unpack_from('<4H',r,0x118),r[0x1c0:0x1d4].hex(),r[0x20c:0x230].hex())
r=mem.rd(s+0x1640,0x580);print('1640',struct.unpack_from('<4H',r,0x118))
