import sys;sys.path[:0]=['.','t30']
import st,mem,struct,re
S,T,X=st.get();x=mem.rd(X,115*0x1774);b=mem.rd(S,1363*0x1278);out=[]
tm=mem.rd(S+0x6254e8,16*0x7a98)
A=set()
for q in range(16):A|={struct.unpack_from('<I',tm,q*0x7a98+0xc+12*k)[0] for k in range(70)}
for j in range(14):A|={struct.unpack_from('<I',x,st.OFF['ex']+j*st.EX+0xc+12*k)[0] for k in range(70)}
D=[]
for i in range(1363):
  r=b[i*0x1278:][:0x1278];k=struct.unpack_from('<I',r,0xc54)[0]
  if k and k not in A:
    n=[r[o:o+84].split(b'\0')[0].decode('utf8','replace') for o in(0,84,168)];D.append((i,hex(k),''.join(n),struct.unpack_from('<I',r,0x10c)[0],r[0x118:0x128].hex()))
    if 'z' in sys.argv:mem.wr(S+i*0x1278,bytes(0x1278));mem.wr(T+i*0x1774,bytes(0x1774))
print(len(D));[print(d) for d in D]
