import sys,re,time,numpy as np;sys.path[:0]=['.','/Volumes/威中Mac/實況野球2026/TheShow球場']
import lgimg as g,txlib,空位 as K
k,n=int(sys.argv[1]),int(sys.argv[2]);t0=time.time()
E=[e for e in K.rdi()[2] if e[0].endswith('.CHK') and (e[2]>=3e6 and e[2]<3e7 or re.match(r'TEAM|SPECT|L2D_',e[0]))];E.sort(key=lambda e:e[2]);c=0
bad=set()
for e in E[k::n]:
  if time.time()-t0>105:print('逾時',c,len(E[k::n]),e[0]);break
  c+=1
  try:b=g.L.read(e[0]);T=list(txlib.locate(b))
  except Exception as x:bad.add(e[0]);continue
  for i,(t,o) in enumerate(T):
    if t['w']*t['h']>512*256 or t['w']<48:continue
    try:a=g.dec(b,t,o)
    except Exception:continue
    x=a[::2,::2,:3].astype(int);G=(abs(x-(17,171,99)).max(2)<22).mean();Cc=(abs(x-(32,210,236)).max(2)<22).mean()
    if G>.3 or Cc>.3:print(e[0],i,t['name'],t['w'],t['h'],round(G,2),round(Cc,2))
print('完',k,c,'讀不到',len(bad),sorted(bad)[:12])
