import sys;sys.path[:0]=['t30','.']
import st,mem,struct
S,T,X,x=st.load();n=mem.rd(S+0x69fea4,1)[0];mp=mem.rd(S+0xef840c,17);t=mem.rd(S+0x6254e8+mp[n]*0x7a98,16)
print('日',struct.unpack('<H',mem.rd(S+0x69ff18,2))[0],'玩家編號',n,'隊',hex(struct.unpack_from('<I',t,4)[0]),'x: page,u,p',x[4],x[5],x[6],'st',list(x[8:25]),'pk',list(x[69:83]))
