import sys;sys.path[:0]=['.','t30']
import st,mem,re,pickle,collections
S,T,X=st.get();A=pickle.load(open('sen.pkl','rb'))['SEN_DRFT.CHK']
tx=lambda b:bytes(b).split(b'\0')[0].decode('utf8','replace')
D={A[32+i*268+84:][:168]:i for i in range(2400)}
b=b''.join(mem.rd(S+o,min(1<<20,0xf00000-o)) for o in range(0,0xf00000,1<<20));t=mem.rd(T,1363*0x1774)
print('S',hex(S),'T',hex(T),'T-S',hex(T-S))
for n,z in(('S',b),('T',t)):
  L=[]
  for m in re.finditer(rb'(?:[\xe3-\xe9][\x80-\xbf]{2}){1,4}\0',z):
    i=m.start()
    k=z[i:i+168]
    if k in D:L.append((i,D[k],tx(k),tx(k[84:])))
  print(n,len(L),[(hex(i),d,f,l) for i,d,f,l in L[:6]],collections.Counter(b[0]-a[0] for a,b in zip(L,L[1:])).most_common(3),hex(L[-1][0]) if L else '')
