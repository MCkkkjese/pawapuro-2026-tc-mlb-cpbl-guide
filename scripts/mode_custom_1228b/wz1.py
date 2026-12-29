from wz import *
A,Z=hirc(L+'bnk'),hirc(S0+'bnk')
par={}
for i,(ty,x) in Z.items():pass
def kids(R):
  K={}
  for i,(ty,x) in R.items():
    K[i]=[v for o in range(0,len(x)-3) for v in[struct.unpack_from('<I',x,o)[0]] if v in R and v!=i]
  return K
import collections
_C={}
def srcs(R,e,acts=(4,)):
  k=id(R)
  if k not in _C:
    D=collections.defaultdict(list)
    for i,(ty,x) in R.items():
      if ty in(2,5,6,7,9):
        for o in range(0,min(len(x)-3,80)):
          v=struct.unpack_from('<I',x,o)[0]
          if v!=i and v in R and R[v][0] in(5,6,7,9):D[v].append(i);break
    _C[k]=D
  D=_C[k];out=set();ty,x=R[e];n=x[0];A_=[struct.unpack_from('<I',x,1+4*q)[0] for q in range(n)]
  for a in A_:
    if a not in R:continue
    y=R[a][1];t=y[1];g=struct.unpack_from('<I',y,2)[0]
    if t not in acts or g not in R:continue   # 4＝Play
    st=[g];seen=set()
    while st:
      i=st.pop()
      if i in seen:continue
      seen.add(i)
      if R[i][0]==2:out.add(struct.unpack_from('<I',R[i][1],5)[0])
      else:st+=D[i]
  return out
fa,PA=pck(L+'pck');fz,PZ=pck(S0+'pck');print(len(PA),len(PZ))
import hashlib
def dig(f,P,i):
  if i not in P:return None
  o,s=P[i];f.seek(o);return s,hashlib.md5(f.read(min(s,1<<20))).hexdigest()[:8]
for r,c in((12,12),(12,14),(12,15),(12,16),(13,16),(12,23),(12,18)):
  e=struct.unpack_from('<I',b,T+r*96+c*4)[0];a=srcs(A,e);z=srcs(Z,e) if e in Z else set();print(r,c,'現',[(hex(i),dig(fa,PA,i)) for i in a][:5],'原',[(hex(i),dig(fz,PZ,i)) for i in z][:5])
