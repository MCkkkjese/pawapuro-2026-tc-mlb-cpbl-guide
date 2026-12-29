import sys;sys.path[:0]=['.','t30']
import st,mem,struct
S,T,X=st.get();d=struct.unpack('<H',mem.rd(S+0x69ff18,2))[0]
print('日',d,[mem.rd(S+0xaf575c+l*0x2c,0x22).hex() for l in(0,1)])
G=mem.rd(S+0x6a2fb8,60000);D=mem.rd(S+0x69ff1a,366*34)
for k in range(272,320):
  r=[(j,hex(struct.unpack_from('<I',G,q*24)[0]),G[q*24+4],G[q*24+5],G[q*24+6],G[q*24+7]) for j,q in enumerate(struct.unpack_from('<17H',D,k*34)) if j and q<2500 and struct.unpack_from('<I',G,q*24)[0]&0x7e0]
  if r:print(k,r)
