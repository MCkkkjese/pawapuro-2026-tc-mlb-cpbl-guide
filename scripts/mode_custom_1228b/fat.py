import sys;sys.path[:0]=['t30','.']
import st,mem,struct,numpy as np
S,T,X,x=st.load();pool=mem.rd(S,1363*0x1278);P={struct.unpack_from('<I',pool,i*0x1278+0xc54)[0]:pool[i*0x1278:(i+1)*0x1278] for i in range(1363)}
tm=[mem.rd(S+0x6254e8+i*0x7a98,0x7a98) for i in range(16)]+[x[st.OFF['ex']+j*st.EX:][:0x7a98] for j in range(14)]
print('日',struct.unpack('<H',mem.rd(S+0x69ff18,2))[0],'我',mem.u8(S+0x69fea4))
for i,t in enumerate(tm):
  r=[struct.unpack_from('<I',t,0xc+k*12)[0] for k in range(29)];v=np.array([struct.unpack_from('<4H',P[p],0xc58) for p in r if p in P])
  if len(v):print(i,hex(struct.unpack_from('<I',t,4)[0]),v.mean(0).astype(int),end=' | ' if i%2==0 else '\n')
