exec(open('wz1.py').read().split("for r,c in((12,12)")[0])
import numpy as np
ev={}   # 事件 → 音檔（Play）
for i,(ty,x) in A.items():
  if ty==4:
    try:
      for s in srcs(A,i,(4,)):ev.setdefault(s,set()).add(i)
    except Exception:pass
ez={}
for i,(ty,x) in Z.items():
  if ty==4:
    try:
      for s in srcs(Z,i,(4,)):ez.setdefault(s,set()).add(i)
    except Exception:pass
w=np.frombuffer(b[:len(b)//4*4],'<u4')
tab={}
for r in range(17):
  for c in range(24):tab.setdefault(struct.unpack_from('<I',b,T+r*96+c*4)[0],[]).append((r,c))
US={}
for i,(ty,x) in A.items():
  if ty==2:US.setdefault(struct.unpack_from('<I',x,5)[0],[]).append(i)
new=[s for s,u in US.items() if any(v not in Z for v in u) and PA[s][1]>3000000]
print('借用音檔',len(new),[hex(s) for s in new][:30])
for s in new:
  old=[e for e in ev.get(s,()) if e in Z];n=[e for e in ev.get(s,()) if e not in Z]
  print(hex(s),round(PA[s][1]/192000,1),'秒','新事件',[(hex(e),tab.get(e)) for e in n][:3],'｜仍會播的原事件',[(hex(e),tab.get(e),[hex(int(k)*4) for k in np.flatnonzero(w==e)][:3]) for e in old][:5],'｜原廠時用它的',[hex(e) for e in ez.get(s,())][:3])
