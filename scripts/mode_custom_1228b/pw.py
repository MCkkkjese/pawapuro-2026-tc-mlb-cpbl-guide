import sys,struct,collections;sys.path.insert(0,'.')
import mem,xa
b=mem.b();r=lambda a:struct.unpack('<Q',mem.rd(a,8))[0]
S=r(r(r(b+0x5453b90)));a=S+0x6a2fb8+2457*24;n=43*24
if sys.argv[1]=='on':print(hex(a),hex(a&0x3fff));print(len(mem.watch(a,n,1)))
else:
  L=mem.watch(1,0) if sys.argv[1]=='off' else mem.watch(0,0)
  for x in L[:6]:print((x[0]-a)//24+2457,(x[0]-a)%24,[ (hex(v-b),xa.f((v-b)//4)) for v in x[1:] if 0<v-b<len(xa.w)*4])
  print(len(L))
