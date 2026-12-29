# 月間MVP 標題：聯盟名與 6～9 月放回日文原圖的格子 → flout/
import sys;sys.path.insert(0,'.')
import flcard as F,lgimg as g,txlib,numpy as np,cv2,圖檔 as G
O=np.clip(np.load('mv0.npy')+.5,0,255).astype('u1');N={'':('中央聯盟','太平洋聯盟')};N.update({k:(v['Q'],v['P']) for k,v in g.V.items()})
S=dict(color=(255,255,255),strokes=[(7,(236,190,20)),(4.5,(150,50,40))]);o=[]
for m,(q,p) in N.items():
  n=m+'REC_MON_MVP.CHK';b=bytearray(G.read(F.D,n));t,of=list(txlib.locate(b))[8];a=g.dec(b,t,of);A=a.copy()
  A[51:157]=0;A[51:157,222:400]=O[51:157,222:400]
  g.put(A,(4,52,216,104),q,36,**S);g.put(A,(4,104,216,156),p,36,**S)
  g.enc(b,t,of,a,A);open('flout/'+n,'wb').write(b)
  z=A[:220]/1.;z=z[...,:3]*(z[...,3:]/255)+90*(1-z[...,3:]/255);o.append(z[...,::-1].astype('u1'))
cv2.imwrite('m3.jpg',np.vstack([np.hstack(o[:2]),np.hstack(o[2:])]))
