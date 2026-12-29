import sys;sys.path[:0]=['t30','.']
import st,mem,struct,json
S,T,X,x=st.load();o=st.OFF
m=mem.rd(X+o['m'],2*30*30*4);d=struct.unpack('<H',mem.rd(S+0x69ff18,2))[0];G=mem.rd(S+0x6a2fb8,2500*24);gt=x[o['gt']:o['gt']+5000]
W=[0]*30;L=[0]*30;R=[0]*30;D=[0]*30
for k in range(2):
  for a in range(30):
    for b in range(30):
      q=m[(k*900+a*30+b)*4:][:4];W[a]+=q[0];L[a]+=q[1];D[a]+=q[2];R[a]+=q[3]
n=sum(G[i*24]&1 for i in range(2500) if G[i*24]);print('日',d,'page',x[4],'打完場數',n);print('勝',W);print('敗',L);print('和',D);print('剩',R)
print('每隊合計',sorted({W[i]+L[i]+D[i]+R[i] for i in range(30)}),'真名次',list(mem.rd(X+o['ex']+14*st.EX+0x7a980,30)))
r=mem.rd(S+0x6b3ca4,224);print([tuple(r[i*14+k] for k in range(6))+(r[i*14+6],) for i in range(16)])
