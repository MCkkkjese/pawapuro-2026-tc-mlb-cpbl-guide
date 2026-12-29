import sys;sys.path[:0]=['t30','.']
import st,mem,struct,numpy as np
S,T,X,x=st.load();pool=np.frombuffer(mem.rd(S,1363*0x1278),np.uint8).reshape(1363,0x1278);pid=pool[:,0xc54:0xc58].copy().view('<u4')[:,0]
idx={p:i for i,p in enumerate(pid) if p}
tm=[mem.rd(S+0x6254e8+i*0x7a98,0x7a98) for i in range(16)]+[x[st.OFF['ex']+j*st.EX:][:0x7a98] for j in range(14)]
g=[];slot=[]
for i,t in enumerate(tm):
  a=[idx[p] for k in range(70) if (p:=struct.unpack_from('<I',t,0xc+k*12)[0]) in idx];g.append(a);slot.append(t[0])
  if i<2 or i in(16,17):
    print(i,'slot',t[0],[t[0xc+k*12:0x18+k*12].hex() for k in range(4)]);print([t[0xc+k*12:0x18+k*12].hex() for k in range(len(a)-2,len(a)+1)])
for o in range(0x1278):
  v=[set(pool[a,o]) for a in g]
  if all(len(s)<=2 for s in v) and len(set(map(lambda s:min(s),v)))>5:print(hex(o),[sorted(map(int,s)) for s in v])
