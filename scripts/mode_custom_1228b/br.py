import sys,struct;sys.path[:0]=['t30','.']
import st,mem
S,T,X,x=st.load();G=mem.rd(S+0x6a2fb8,2500*24)
for i in list(range(2432,2457)):
  print(i,hex(struct.unpack_from('<I',G,i*24)[0]),G[i*24+4],G[i*24+5],G[i*24+6],G[i*24+7],end=' | ')
print()
for l in(0,1):print(mem.rd(S+0xaf575c+l*44,44).hex())
r=mem.rd(S+0x6b3ca4,224);print([(r[i*14],r[i*14+1]) for i in range(16)])
for i in range(16):
  t=mem.rd(S+0x6254e8+i*0x7a98,16);print(t[0],hex(struct.unpack_from('<H',t,4)[0]),end='  ')
print('u',x[5],'p',x[6],'al',x[7],'st',list(x[8:25]),'xt',list(x[25:39]),'d',struct.unpack('<H',mem.rd(S+0x69ff18,2))[0])
