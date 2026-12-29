import sys,struct,collections;sys.path[:0]=['t30','.']
import st,mem
S,T,X,x=st.load();G=mem.rd(S+0x6a2fb8,2500*24);D=mem.rd(S+0x69ff1a,366*34);o=st.OFF
r=collections.defaultdict(lambda:[0,0,0])
for k in range(366):
  for j in range(16):
    v=struct.unpack_from('<H',D,k*34+2+j*2)[0]
    if v<2430 and G[v*24]&1:
      h,a=x[o['gt']+2*v],x[o['gt']+2*v+1];q=r[k//10];s=G[v*24+6]+G[v*24+7];q[0]+=s;q[1]+=2;q[2]+=(abs(G[v*24+6]-G[v*24+7])>9)
for k in sorted(r):print(k*10,'日 每隊得分',round(r[k][0]/r[k][1],2),'場',r[k][1]//2,'差十分以上',r[k][2])
