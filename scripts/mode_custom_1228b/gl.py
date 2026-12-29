import sys;sys.path.insert(0,'.')
import mem,json,struct
buf=json.load(open('ulog3.json'));print('n',mem.u64(buf))
o=struct.unpack('<Q',mem.rd(buf+32,8))[0]
print('num',mem.u32(o+0x104),'pat',hex(mem.u64(o+0xf0)),hex(mem.u64(o+0xf8)))
g=mem.u64(o+0xf8);h=mem.rd(g,0x40);print(h.hex(' ',4));a=struct.unpack_from('<I',h,0x10)[0];b=struct.unpack_from('<I',h,0x20)[0]
for i in range(24):print(i,struct.unpack('<6h',mem.rd(g+a+i*12,12)))
print(struct.unpack('<8h',mem.rd(g+b,16)))
