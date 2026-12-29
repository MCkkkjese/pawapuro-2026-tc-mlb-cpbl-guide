import mem,struct
b=mem.b();q=lambda a:struct.unpack('<Q',mem.rd(a,8))[0]
def find():
  v=q(b+0x54548b8)+0x10;p=struct.pack('<Q',v);o=[]
  for a,z,pr in mem.regs():
    if pr&2 and 0x7000000000<=a and not(b<=a<b+0xd700000):
      for off in range(0,z,1<<24):
        try:d=mem.rd(a+off,min(1<<24,z-off))
        except Exception:break
        i=-1
        while(i:=d.find(p,i+1))>=0:
          if i%8==0:o.append(a+off+i)
  return o
if __name__=='__main__':
  V=find();print([hex(x) for x in V])
  for v in V:
    d=q(v+0x2d0)
    if not 0x7000000000<d<0x8000000000:continue
    s=q(d+0x4c8);print('view',hex(v),'data',hex(d),'sel',hex(s));x=mem.rd(s,0xa0)
    for i in range(0,0xa0,32):print(hex(i),x[i:i+32].hex(' ',4))
    e=mem.rd(d+0x4b8,0x120)
    for i in range(0,0x120,16):print(hex(0x4b8+i),e[i:i+16].hex(' '))
    print({hex(k):hex(q(v+k)) for k in(0x10,0x2d8,0x2e0,0x2e8,0x2f0,0x2f8)});print(mem.rd(v+0x300,0x28).hex(' '))
