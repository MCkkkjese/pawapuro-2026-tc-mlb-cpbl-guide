import sys;sys.path[:0]=['t30','.']
import mem,struct,st,numpy as np
S,T,X,x=st.load()
t=np.frombuffer(mem.rd(S+0xaf58fc,0x26c*0x598),np.uint8).reshape(0x26c,0x598)
u=t.any(1);print('用到',u.sum(),'前8欄',t[:3,:32].tolist())
pl=np.frombuffer(mem.rd(S,1363*0x1278),np.uint8).reshape(1363,0x1278)
pid=pl[:,0xc54:0xc58].copy().view('<u4')[:,0]
w=t[:, :8].copy().view('<u4');print('欄0',w[:12],w[-6:])
s=set(int(v) for v in pid if v);print('球員',len(s))
for c in range(0,0x40,4):
  v=t[:,c:c+4].copy().view('<u4')[:,0];print(hex(c),len(set(v.tolist())&s),end=' ')
