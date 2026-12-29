# sheet.py 檔[:起-迄] … → m.jpg
import sys,numpy as np,cv2;sys.path.insert(0,'.')
import lgimg as g,txlib
R=[]
for s in sys.argv[1:]:
  n,_,r=s.partition(':');b=g.L.read(n+'.CHK');T=list(txlib.locate(b));lo,hi=(map(int,r.split('-')) if r else (0,len(T)-1))
  print(n,len(T))
  for i in range(lo,min(hi,len(T)-1)+1):
    t,o=T[i]
    try:a=g.dec(b,t,o)
    except Exception as e:print(i,e);continue
    al=a[...,3:]/255.;q=(a[...,2::-1]*al+90*(1-al)).astype(np.uint8);k=200/max(q.shape[:2]);q=cv2.resize(q,None,fx=k,fy=k,interpolation=cv2.INTER_AREA);z=np.zeros((216,204,3),np.uint8);z[14:14+q.shape[0],:q.shape[1]]=q;cv2.putText(z,'%s_%d %dx%d'%(n[-9:],i,t['w'],t['h']),(0,11),0,.36,(0,255,0),1);R.append(z)
while len(R)%9:R.append(R[0]*0)
cv2.imwrite('m.jpg',np.vstack([np.hstack(R[i:i+9]) for i in range(0,len(R),9)]))
