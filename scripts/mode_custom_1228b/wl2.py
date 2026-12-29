import sys;sys.path[:0]=['.','t30']
import st,mem
from collections import Counter
S,T,X=st.get();b=mem.b();a=S+int(sys.argv[2],16)
if sys.argv[1]=='on':mem.watch(a,int(sys.argv[3],0),0)
else:
  r=mem.watch(a,0,0);c=Counter(tuple(hex(v-b) if 0<v-b<0x3000000 else '-' for v in q[1:14]) for q in r);print(len(r))
  for k,v in c.items():print(v,' '.join(k))
