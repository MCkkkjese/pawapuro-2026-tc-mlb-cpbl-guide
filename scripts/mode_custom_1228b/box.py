import sys;sys.path[:0]=['t30','.']
import mem,struct,st
S,T,X,x=st.load();print('日',struct.unpack('<H',mem.rd(S+0x69ff18,2))[0],'page',x[4],'st',list(x[8:25]))
b=mem.b();Q=0xFB7D7C-0  # 可能是主或客
for off in(Q,Q-0xc0c,Q+0xc0c):
  h=mem.rd(S+off,0xc0c);ids=[struct.unpack_from('<I',h,0xc+i*0x60)[0] for i in range(32)]
  print(hex(off),h[:12].hex(' '),[hex(v) for v in ids])
for a in(0x6180d08,0x61a1458):
  m=mem.rd(b+a,32*0x214);print([ (m[i*0x214:i*0x214+24].split(b'\0')[0].decode('utf8','replace'),) for i in range(28)][:28])
