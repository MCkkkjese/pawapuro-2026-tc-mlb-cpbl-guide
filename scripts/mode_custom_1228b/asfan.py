# 投票結果頁的聯盟標誌 → flout/
import sys;sys.path.insert(0,'.')
import flcard as F,lgimg as g,txlib,numpy as np,cv2,圖檔 as G
o=[]
for m,(q,p) in {'M':('NL','AL'),'C':('中職','中職'),'F':('一','二')}.items():
  b=bytearray(G.read(F.D,'REC_AS_FAN.CHK'));t,of=list(txlib.locate(b))[1];a=g.dec(b,t,of);A=a.copy()
  A[210:358,590:730]=0;A[203:358,766:890]=0;A[215:358,890:908]=0
  for cx,s,c in((652,q,(200,30,40)),(839,p,(25,70,160))):
    k=np.zeros((600,600,4),'f4');cv2.circle(k,(312,316),280,(27,72,110,255),-1);cv2.circle(k,(300,300),280,(255,255,255,255),-1);cv2.circle(k,(300,300),266,c+(255,),-1);k=cv2.resize(k,(150,150),interpolation=cv2.INTER_AREA)
    T=np.zeros((150,150,4),'u1');g.put(T,(12,12,138,138),s,54 if s=='中職' else 72 if len(s)>1 else 84,(255,255,255),[(1,(255,255,255))]);al=T[...,3:]/255.
    k[...,:3]=np.where(k[...,3:]>0,k[...,:3]*255/np.maximum(k[...,3:],1),0);k[...,:3]=T[...,:3]*al+k[...,:3]*(1-al)
    R=A[207:357,cx-75:cx+75].astype('f4');f=k[...,3:]/255;ra=R[...,3:]/255;oa=f+ra*(1-f);rgb=np.where(oa>0,(k[...,:3]*f+R[...,:3]*ra*(1-f))/np.maximum(oa,1e-6),0)
    A[207:357,cx-75:cx+75]=np.clip(np.concatenate([rgb,oa*255],2)+.5,0,255).astype('u1')
  g.enc(b,t,of,a,A);open('flout/'+m+'REC_AS_FAN.CHK','wb').write(b)
  z=A[170:400,480:1024]/1.;o.append((z[...,:3]*(z[...,3:]/255)+90*(1-z[...,3:]/255))[...,::-1].astype('u1'))
cv2.imwrite('m3.jpg',np.vstack(o))
