import sys,re
R='/Volumes/威中Mac/實況野球2026'
sys.path[:0]=['.',R+'/貼圖中文化',R+'/TheShow球場']
import 圖檔 as G,flcard as F,空位 as K,time
t0=time.time();q=[x.encode(e) for x in ('お前の要望','調度起用','要不要放著') for e in ('utf8','utf-16le')]
for e in K.rdi(F.D+'/RES00.RDI')[2]:
  n=e[0]
  if not re.match(r'(FA|C\d|ST\d|G2D_LIFE)',n):continue
  try:b=G.read(F.D,n)
  except BaseException:continue
  for k in q:
    if k in b:print(n,len(b),q.index(k),flush=True)
print('done',time.time()-t0)
