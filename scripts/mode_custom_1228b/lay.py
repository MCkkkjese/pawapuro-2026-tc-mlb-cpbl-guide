import sys;sys.path.insert(0,'.')
import mem,json,struct
buf=json.load(open('ulog3.json'));o=struct.unpack('<Q',mem.rd(buf+32,8))[0];p=mem.u64(o+0xf0);n=mem.u32(p+0x100);a=mem.u64(p+0x110);b=mem.b()
print('數',mem.u64(buf),n,mem.u32(p+0x104))
for i in range(n):
  c=mem.u64(a+8*i);print(i,hex(c),mem.u32(c+0xe0),hex(mem.u64(mem.u64(c)+0x90)-b))
c=mem.u64(mem.u64(p+0x118));print(hex(c),hex(mem.u64(mem.u64(c)+0x90)-b))
