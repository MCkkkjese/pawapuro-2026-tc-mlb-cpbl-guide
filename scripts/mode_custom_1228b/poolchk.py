import sys;sys.path[:0]=['.','t30']
import st,mem,farm as F,collections
S,T,X=st.get();en,cn=F.names();import pros
g=int(sys.argv[1]);ok={x[0] for x in (cn if g else en)};real={(r['姓名'].split('．')[0] if g else F.disp(*F.split(r['姓名']))) for r in pros.load(g)}
b=mem.rd(S+0xc859c0,140*524);C=collections.Counter();bad=[]
for k in range(140):
  n=b[k*524:k*524+84].split(b'\0')[0].decode('utf8','replace');c='真人' if n in real else '虛構' if n in ok else '其他';C[c]+=1
  if c=='其他':bad.append((k,n))
print(mem.u32(S+0x69ff10),mem.u32(S+0x69ff18)&0xffff,dict(C),bad[:20])
