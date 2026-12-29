import sys,struct;sys.path[:0]=['t30','.']
import st,mem
S,T,X,x=st.load();o=st.OFF
G=mem.rd(S+0x6a2fb8,2500*24);d=struct.unpack('<H',mem.rd(S+0x69ff18,2))[0]
D=mem.rd(S+0x69ff1a,366*34);w={}
for k in range(366):
  for j in range(16):
    v=struct.unpack_from('<H',D,k*34+2+j*2)[0]
    if v<2500:w.setdefault(v,[]).append(k)
print('日',d,'補賽列',[(i,hex(struct.unpack_from('<I',G,i*24)[0]),G[i*24+4],G[i*24+5],struct.unpack_from('<I',G,i*24+20)[0],w.get(i),x[o['gt']+2*i:][:2]) for i in range(2457,2500) if any(G[i*24:i*24+24])])
P=[(i,struct.unpack_from('<I',G,i*24+20)[0],w.get(i)) for i in range(2457) if struct.unpack_from('<I',G,i*24+20)[0]]
print('延期',P[:40],len(P))
import collections
r=[0,0,0,0]
for i in range(2430):
  if G[i*24]&1:
    q=0 if w.get(i,[0])[0]<60 else 1;r[q*2]+=G[i*24+6]+G[i*24+7];r[q*2+1]+=2
print('每隊得分 前/後',[round(r[k]/max(1,r[k+1]),2) for k in(0,2)],r)
