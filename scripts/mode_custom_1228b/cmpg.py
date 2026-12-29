import sys;sys.path[:0]=['.','t30']
import st,struct,mem,numpy as np
S,T,X,x=st.load();pool=np.frombuffer(mem.rd(S,1363*0x1278),'u1').reshape(1363,0x1278);tr=np.frombuffer(mem.rd(T,1248*0x1774),'u1').reshape(1248,0x1774)
np.save('pool27.npy',pool);np.save('tr27.npy',tr);open('x27.bin','wb').write(x)
P={int.from_bytes(pool[i,0xc54:0xc58].tobytes(),'little'):i for i in range(1363)}
z={k:i for i,k in P.items()}
W=x[39:69];mp=mem.rd(S+0xef840c,17);tm=mem.rd(S+0x6254e8,16*0x7a98);open('tm27.bin','wb').write(tm+mp)
OLD=set('tex min kc det tb laa oak lad sd nym phi atl chc wsh'.split());N='nyy,bos,hou,bal,tex,sea,tor,cle,min,kc,det,tb,laa,oak,cws,lad,sd,nym,phi,atl,chc,mil,ari,sf,cin,stl,pit,mia,wsh,col'.split(',')
G=[[],[]]
for t in range(30):
  w=W[t];b=tm[mp[w]*0x7a98:] if w<0x80 else x[st.OFF['ex']+(w&15)*st.EX:]
  for q in range(70):
    k=struct.unpack_from('<I',b,0xc+12*q)[0]
    if k in P and k:G[N[t] in OLD].append(P[k])
print(len(G[0]),len(G[1]))
def show(nm,a):
  A=a[[i for i in G[0] if i<len(a)]];B=a[[i for i in G[1] if i<len(a)]]
  fa=(A!=0).mean(0);fb=(B!=0).mean(0);ma=A.mean(0);mb=B.mean(0);d=np.abs(fa-fb)>.25;i=0;L=len(d)
  while i<L:
    if d[i]:
      j=i
      while j<L and d[j:j+12].any():j+=1
      print(nm,hex(i),hex(j),'歸零組非零率 %.2f 漏掉組 %.2f'%(fa[i:j][d[i:j]].mean(),fb[i:j][d[i:j]].mean()));i=j
    i+=1
show('球員',pool);show('履歷',tr)
