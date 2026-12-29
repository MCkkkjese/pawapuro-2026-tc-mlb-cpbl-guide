import sys;sys.path[:0]=['t30','.']
import mem,sea,struct
S=sea.S();pool=mem.rd(S,1363*0x1278);P={struct.unpack_from('<I',pool,i*0x1278+0xc54)[0]:pool[i*0x1278:(i+1)*0x1278] for i in range(1363)}
print('日',struct.unpack('<H',mem.rd(S+0x69ff18,2))[0])
for i in map(int,sys.argv[1:]):
  t=mem.rd(S+0x6254e8+i*0x7a98,0x7a98);print('隊',i,'槽',t[0],hex(struct.unpack_from('<I',t,4)[0]),'user',t[0x15f4]&1)
  for k in range(70):
    e=t[0xc+k*12:0x18+k*12];p=struct.unpack_from('<I',e)[0]
    if not p or p not in P:continue
    q=P[p]
    if q[0x137]&0x7f or e[7]:print('  ',k,p,q[:20].split(b'\0')[0].decode('utf8','replace'),'e',e[4:].hex(),'role %02x'%(q[0x137]&0x7f),struct.unpack_from('<4H',q,0xc58))
