# jo.py 檔 … → m.jpg（日文原圖）
import sys,numpy as np,cv2;sys.path.insert(0,'.')
import lgimg as g,txlib
L=type(g.L)(True);R=[];S=380
for s in sys.argv[1:]:
  n,_,r=s.partition(':');b=L.read(n+'.CHK');T=list(txlib.locate(b))
  for i in (range(len(T)) if not r else map(int,r.split(','))):
    t,o=T[i]
    try:a=g.dec(b,t,o)
    except Exception as e:print(n,i,e);continue
    al=a[...,3:]/255.;q=(a[...,2::-1]*al+90*(1-al)).astype(np.uint8);k=S/max(q.shape[:2]);q=cv2.resize(q,None,fx=k,fy=k,interpolation=cv2.INTER_AREA);z=np.zeros((S+16,S+4,3),np.uint8);z[14:14+q.shape[0],:q.shape[1]]=q;cv2.putText(z,'%s_%d %dx%d'%(n,i,t['w'],t['h']),(0,11),0,.36,(0,255,0),1);R.append(z)
while len(R)%5:R.append(R[0]*0)
cv2.imwrite('m.jpg',np.vstack([np.hstack(R[i:i+5]) for i in range(0,len(R),5)]))
