import sys,numpy as np,cv2,re;sys.path[:0]=['.','/Volumes/威中Mac/實況野球2026/TheShow球場']
import lgimg as g,txlib,空位 as K
rx=re.compile(sys.argv[1]);out=sys.argv[2];sk=re.compile(sys.argv[3]) if len(sys.argv)>3 else None
R=[]
for e in K.rdi()[2]:
  n=e[0][:-4]
  if not e[0].endswith('.CHK') or not rx.match(n) or (sk and sk.match(n)):continue
  try:b=g.L.read(e[0]);T=list(txlib.locate(b))
  except Exception:continue
  for i,(t,o) in enumerate(T):
    if max(t['w'],t['h'])<128:continue
    try:a=g.dec(b,t,o)
    except Exception:continue
    al=a[...,3:]/255.;q=(a[...,2::-1]*al+90*(1-al)).astype(np.uint8);k=min(1,380/max(q.shape[:2]));q=cv2.resize(q,None,fx=k,fy=k,interpolation=cv2.INTER_AREA)
    z=np.zeros((q.shape[0]+13,q.shape[1]+4,3),np.uint8);z[13:,:q.shape[1]]=q;cv2.putText(z,'%s_%d'%(n[:22],i),(0,10),0,.34,(0,255,0),1);R.append(z)
R.sort(key=lambda z:-z.shape[0]);W=1920;H=1500;pg=[];c=np.zeros((H,W,3),np.uint8);x=y=h=0
for z in R:
  if z.shape[1]<90:z=np.hstack([z,np.zeros((z.shape[0],90-z.shape[1],3),np.uint8)])
  if x+z.shape[1]>W:x=0;y+=h;h=0
  if y+z.shape[0]>H:pg.append(c);c=np.zeros((H,W,3),np.uint8);x=y=h=0
  c[y:y+z.shape[0],x:x+z.shape[1]]=z;x+=z.shape[1];h=max(h,z.shape[0])
pg.append(c)
for i,c in enumerate(pg):cv2.imwrite(f'{out}{i}.jpg',c)
print(len(R),len(pg))
