import sys;sys.path[:0]=['t30','.']
import mem,struct,st
S,T,X,x=st.load()
d=struct.unpack('<H',mem.rd(S+0x69ff18,2))[0]
print('日',d,'page',x[4])
print('當日列',mem.rd(S+0x69ff1a+d*34,34).hex(' ',2)); print('前一列',mem.rd(S+0x69ff1a+(d-1)*34,34).hex(' ',2))
M=mem.rd(S+0xef840c,48);print('MAP',list(M))
for i in range(16):
  t=mem.rd(S+0x6254e8+i*0x7a98,0x60);n=mem.rd(S+0x6254e8+i*0x7a98+0xc,840)
  print(i,'槽',t[0],'rid',hex(struct.unpack_from('<I',t,4)[0]),'kind',t[8],'名單前4',[n[k*12:k*12+12].hex() for k in range(4)],'非空',sum(any(n[k*12:k*12+12]) for k in range(70)))
