# 季賽主畫面標題：季後賽／總冠軍賽／交流賽 → flout/（美職、中職、自由）
import sys;sys.path.insert(0,'.')
import flcard as F,lgimg as g,txlib,numpy as np,cv2,圖檔 as G
W=(255,255,255);R=[(13,(70,24,16)),(8,(216,72,60))];B=[(8,(150,150,150)),(6,(26,26,26))]
T={'M':{169:'跨聯盟比賽',171:'季後賽',172:'世界大賽',156:'外卡系列賽',0:'分區／聯盟冠軍賽'},
   'C':{171:'季後挑戰賽',172:'台灣大賽',156:'５戰３勝制',0:'５戰３勝制'},'F':{171:'季後系列賽',172:'總冠軍賽',0:'決勝輪'}}
o=[]
for m,D in T.items():
  n=m+'PEN_MAIN_MENU.CHK';b=bytearray(G.read(F.D,n));L=list(txlib.locate(b))
  for i,z in D.items():
    t,of=L[i];a=g.dec(b,t,of);A=a.copy();A[:]=0
    if i>100 and i!=156:g.put(A,(20,0,820,140),z,86,W,R,((255,255,255),(226,226,226)))
    else:g.put(A,(20,0,490,64),z,40,W,B)
    (g.encmip if t['blob']>t['w']*t['h'] else g.enc)(*((b,t,of,A) if t['blob']>t['w']*t['h'] else (b,t,of,a,A)))
    q=g.dec(bytes(b),t,of)/1.;q=q[...,:3]*(q[...,3:]/255)+90*(1-q[...,3:]/255);q=cv2.resize(q[...,::-1].astype('u1'),(512,q.shape[0]*512//q.shape[1]));c=np.zeros((130,520,3),'u1');c[:q.shape[0],:512]=q;o.append(c)
  open('flout/'+n,'wb').write(b)
cv2.imwrite('m3.jpg',np.vstack([np.hstack(o[i:i+3]) for i in range(0,len(o),3)]))
