import sys;sys.path.insert(0,'.')
import flcard as F,lgimg as g,txlib,numpy as np,cv2,圖檔 as G,os
o=[]
for m,(q,p) in {'M':('NL','AL'),'C':('中職','中職'),'F':('一','二')}.items():
  n=m+'REC_CS.CHK';f='flout/'+n;b=bytearray(G.read(F.D,n));t,of=list(txlib.locate(b))[1];a=g.dec(b,t,of);A=a.copy();A[0:82,360:512]=0
  for cx,s,c in((398,q,(200,30,40)),(473,p,(25,70,160))):
    k=np.zeros((160,160,4),'u1');cv2.circle(k,(80,80),70,(255,255,255,255),-1,cv2.LINE_AA);cv2.circle(k,(80,80),64,c+(255,),-1,cv2.LINE_AA);k=cv2.resize(k,(80,80),interpolation=cv2.INTER_AREA)
    T=np.zeros((80,80,4),'u1');g.put(T,(8,8,72,72),s,28 if s=='中職' else 38 if len(s)>1 else 44,(255,255,255),[(1,(255,255,255))]);al=T[...,3:]/255.;kk=(T[...,:3]*al+k[...,:3]*(1-al)+.5).astype('u1');k[...,:3]=np.where(T[...,3:]>0,kk,k[...,:3])
    x=cx-40;w=min(80,512-x);A[0:80,x:x+w]=k[:,:w]
  g.enc(b,t,of,a,A);open(f,'wb').write(b);z=A[...,:3]*(A[...,3:]/255.)+90*(1-A[...,3:]/255.);o.append(z[...,::-1].astype('u1'))
cv2.imwrite('m3.jpg',np.vstack(o))
