import sys;sys.path[:0]=['t30','.']
import mem,struct
b=mem.b()
buf=int(open('trap2.buf').read());r=struct.unpack('<10Q',mem.rd(buf,80));print('攔到' if r[0] else '還沒攔到',[hex(v) for v in r])
for a,cnt in((0x6180d08,0x6180d04),(0x61a1458,0x6190044)):
  m=mem.rd(b+a,0x214*32);f=mem.rd(b+a+0x92c0-8,0x17c*32);print(hex(a),mem.rd(b+cnt,4).hex())
  for i in range(32):
    w=struct.unpack_from('<5H',f,i*0x17c)
    if any(w[:5]):print(' ',i,'勝敗救',w,'名',m[i*0x214:i*0x214+16].hex(' '))
