import sys;sys.path[:0]=['t30','.']
import mem,struct,st
S,T,X,x=st.load();d=struct.unpack('<H',mem.rd(S+0x69ff18,2))[0]
row=struct.unpack('<17H',mem.rd(S+0x69ff1a+d*34,34));G=mem.rd(S+0x6a2fb8,2500*24)
for i in row[1:]:
  if i and i<2500: print(i,G[i*24:i*24+24].hex(' '))
D={}
for i in range(16):
  D[i+1]=mem.rd(S+0x6254e8+i*0x7a98,0x7a98)
  t=D[i+1];ids=[struct.unpack_from('<H',t,0xc+k*12)[0] for k in range(70)]
  print(i+1,hex(struct.unpack_from('<I',t,4)[0]),'kind',t[8],'頭',t[:12].hex(' '),'名單後 0x354:',t[0x354:0x3b4].hex(' ',2))
