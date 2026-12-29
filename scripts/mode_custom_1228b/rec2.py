import sys;sys.path[:0]=['t30','.']
import mem,struct,st,numpy as np
S,T,X,x=st.load()
pl=np.frombuffer(mem.rd(S,1363*0x1278),np.uint8).reshape(1363,0x1278)
pid=pl[:,0xc54:0xc58].copy().view('<u4')[:,0];on=pid!=0
for c in range(0,0x1278,2):
  v=pl[on][:,c:c+2].copy().view('<u2')[:,0];n=v[(v>0)&(v<=620)]
  if len(set(n.tolist()))>=600 and len(n)<700:print(hex(c),len(n),'零',(v==0).sum(),'大於',(v>620).sum(),v[:8])
# 各隊沒有格子的人數
