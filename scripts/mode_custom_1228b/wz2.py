exec(open('wz1.py').read().split("for r,c in((12,12)")[0])
US={}
for i,(ty,x) in A.items():
  if ty==2:US.setdefault(struct.unpack_from('<I',x,5)[0],[]).append(i)
need={}
for r in range(17):
  for c in range(12,17):
    e=struct.unpack_from('<I',b,O+r*68+c*4)[0]
    if e not in Z:continue
    for s in srcs(Z,e):need.setdefault(s,set()).add((r,c))
print('通用曲用到的音檔',len(need));bad=[];conf=[]
for s,w in need.items():
  same=dig(fa,PA,s)==dig(fz,PZ,s) and (PA.get(s) or [0,0])[1]==(PZ.get(s) or [0,0])[1]
  new=[u for u in US.get(s,[]) if u not in Z]
  if not same:
    bad.append(s)
    if new:conf.append((hex(s),len(new)))
print('音檔被換',len(bad),'同時被新增曲目借用',len(conf),conf[:10])
from collections import Counter
print(Counter(r for s in bad for r,c in need[s]))
so=[i for i,(ty,x) in Z.items() if ty==2 and struct.unpack_from('<I',x,5)[0] in need]
print('聲音物件',len(so),'被改',sum(A.get(i)!=Z[i] for i in so));other=[i for i in Z if A.get(i)!=Z[i]];print('所有被改的原有物件',len(other),Counter(Z[i][0] for i in other))
tot=sum(PZ[s][1] for s in bad if s in PZ);print('原音檔合計 MB',tot/1e6)
