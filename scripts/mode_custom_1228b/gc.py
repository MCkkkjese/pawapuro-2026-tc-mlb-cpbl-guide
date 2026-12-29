import mem,struct,collections
b=mem.b();q=lambda a:struct.unpack('<Q',mem.rd(a,8))[0]
S=q(q(b+0xc5340f8));G=mem.rd(S+0x6a2fb8,2500*24);c=collections.Counter();f=collections.Counter();h=collections.Counter()
for i in range(2500):
  fl,H,A=struct.unpack_from('<IBB',G,i*24)
  f[hex(fl)]+=1
  if fl in(8,16) and H and A:c[H]+=1;c[A]+=1;h[H]+=1
print(dict(sorted(c.items())),'主場',dict(sorted(h.items())),f)
