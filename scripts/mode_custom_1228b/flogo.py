import sys,re
R='/Volumes/威中Mac/實況野球2026';sys.path[:0]=['.',R+'/貼圖中文化',R+'/TheShow球場']
import 圖檔 as G,flcard as F,空位 as K,txlib,lgimg as g,cv2,numpy as np
from concurrent.futures import ThreadPoolExecutor
b=bytearray(G.read(F.D,'REC_CS.CHK'));t,o=list(txlib.locate(b))[1];a=g.dec(b,t,o)
pm=lambda a:(a[...,:3]*(a[...,3:]/255.)+90*(1-a[...,3:]/255.)).astype('f4')
z=pm(a)[:,360:440];cv2.imwrite('lg.png',z[...,::-1]);T=[cv2.resize(z[:80],None,fx=s,fy=s) for s in(.5,.75,1,1.5)]
def one(n):
  r=[]
  try:b=bytearray(G.read(F.D,n))
  except Exception:return r
  if len(b)>12e6:return r
  try:L=list(txlib.locate(b))
  except Exception:return r
  for i,(t,o) in enumerate(L):
    if t['w']*t['h']>1100000 or t['w']<64:continue
    try:z=pm(g.dec(b,t,o))
    except Exception:continue
    red=(z[...,0]>200)&(z[...,1]<60)&(z[...,2]<70)
    if red.sum()<300:continue
    for k in T:
      if k.shape[0]<=z.shape[0] and k.shape[1]<=z.shape[1]:
        v=cv2.minMaxLoc(cv2.matchTemplate(z,k,cv2.TM_CCOEFF_NORMED))
        if v[1]>.8:r.append((n,i,z.shape[:2],v[3],k.shape[0],round(v[1],2)))
  return r
N=[e[0] for e in K.rdi(F.D+'/RES00.RDI')[2] if not re.match(r'(PEN_|REC_|SEN_|[MCF](PEN|REC)_|FA|C\d|ST)',e[0]) and e[0].endswith('.CHK')]
for n in N:
  for x in one(n):print(*x,flush=True)
print('done')
