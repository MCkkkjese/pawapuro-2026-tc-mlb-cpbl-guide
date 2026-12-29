import sys;sys.path[:0]=['t30','.']
import mem,struct,st
S,T,X,x=st.load();o=st.OFF;print(o)
gt=x[o['gt']:o['gt']+5000];wh=x[39:69];print('wh',[hex(v) for v in wh],'pk',list(x[69:83]))
d=struct.unpack('<H',mem.rd(S+0x69ff18,2))[0];r=struct.unpack('<17H',mem.rd(S+0x69ff1a+d*34,34));G=mem.rd(S+0x6a2fb8,2500*24)
for i in r[1:16]:
  h,a=gt[i*2],gt[i*2+1];print(i,'tag',h,a,'wh',hex(wh[h]),hex(wh[a]),'G',hex(G[i*24+4]),hex(G[i*24+5]),'done',G[i*24]&1)
