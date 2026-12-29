import sys,struct,time;sys.path.insert(0,'.')
import mem,xa
b=mem.b();r=lambda a:struct.unpack('<Q',mem.rd(a,8))[0]
S=r(r(r(b+0x5453b90)));a=S+0x6a2fb8+2465*24;n=30*24;t=time.time();seen=0
while time.time()-t<float(sys.argv[1]):
  L=mem.watch(0,0)
  if L:
    for x in L[:4]:print((x[0]-a)//24+2465,(x[0]-a)%24,[ (hex(v-b),xa.f((v-b)//4)) for v in x[1:] if 0<v-b<len(xa.w)*4])
    seen+=len(L)
    if seen>3:break
  mem.watch(a,n,1);time.sleep(.004)
mem.watch(1,0);print(seen,struct.unpack('<H',mem.rd(S+0x69ff18,2))[0])
