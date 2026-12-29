import sys;sys.path[:0]=['.','t30']
import st,mem,struct,collections
S,T,X=st.get();c=mem.rd(S+0x69fe68,0x50);print(c.hex())
G=mem.rd(S+0x6a2fb8,2500*24);days=mem.rd(S+0x69ff1a,366*34);C=collections.Counter();H=collections.Counter();F=collections.Counter();last=0;fd=None
for d in range(366):
  h=struct.unpack_from('<17H',days,d*34)
  for g in h[1:]:
    if g<2500:
      f,hh,a=struct.unpack_from('<IBB',G,g*24);F[hex(f&~1)]+=1
      if f&0x18:C[tuple(sorted((hh,a)))]+=1;H[hh]+=1;last=d;fd=fd or d
print('場數',{t:sum(v for k,v in C.items() if t in k) for t in H},'主場',dict(H),'對戰',collections.Counter(C.values()),'首末日',fd,last,F)
R=mem.rd(S+0x6b3ca4,16*14);print([R[i*14:i*14+14].hex() for i in range(16)])
