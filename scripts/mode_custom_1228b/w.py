import mem,sea,sys
from collections import Counter
b=mem.b();S=sea.S()
if sys.argv[1]=='on':mem.watch(S+int(sys.argv[2],16),int(sys.argv[3],16),int(sys.argv[4]) if len(sys.argv)>4 else 1)
elif sys.argv[1]=='ab':mem.watch(int(sys.argv[2],16),int(sys.argv[3],16),int(sys.argv[4]) if len(sys.argv)>4 else 1)
else:
  r=mem.watch(1,0);D=int(sys.argv[2]) if len(sys.argv)>2 else 5
  c=Counter(tuple(hex(q-b) if 0<=q-b<0x3000000 else '-' for q in x[1:1+D]) for x in r);print(len(r))
  for k,v in c.most_common(20):print(v,*k)
  print([hex(x[0]-S) for x in r[:12]])
