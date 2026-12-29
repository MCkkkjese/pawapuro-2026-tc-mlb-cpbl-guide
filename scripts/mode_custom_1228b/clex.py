# 季後賽對戰圖 PEN_EV_CLEX：四種賽制 → flout/
import flcard as F,lgimg as g,txlib,numpy as np,cv2,圖檔 as G,os
F.K=2048/1400
T={'':('高潮系列賽冠軍','晉級日本大賽','決勝輪','先拿４勝，第１名先得１勝','例行賽第１名','第一階段','３戰２勝制','例行賽第２名','例行賽第３名'),
 'M':('聯盟冠軍賽','７戰４勝，勝者晉級世界大賽','分區系列賽','５戰３勝制','第１、２種子','外卡系列賽','３戰２勝制','第３、４種子','第５、６種子'),
 'C':('總冠軍','台灣大賽的勝隊','台灣大賽','７戰４勝制','例行賽第１名','季後挑戰賽','５戰３勝制','例行賽第２名','例行賽第３名'),
 'F':('季後系列賽冠軍','晉級總冠軍賽','決勝輪','先拿４勝，第１名先得１勝','例行賽第１名','第一階段','３戰２勝制','例行賽第２名','例行賽第３名')}
S=[];R='ios/PEN_EV_CLEX.CHK'
if not os.path.exists(R):open(R,'wb').write(G.read(F.D,'PEN_EV_CLEX.CHK'))
def cl(a,x0,y0,x1,y1):F.fill(a,x0,y0,x1,y1)
for m,t in T.items():
  b=bytearray(open(R,'rb').read());tt,o=list(txlib.locate(b))[0];a=g.dec(b,tt,o);A=a.copy()
  cl(A,274,16,777,101);F.tx(A,274,777,41,t[0],36);F.tx(A,274,777,82,t[1],22)
  cl(A,388,168,660,240);F.tx(A,384,664,190,t[2],29);F.tx(A,384,664,224,t[3],20,s=())
  cl(A,58,280,322,316);F.tx(A,58,322,298,t[4],24,s=())
  cl(A,611,268,887,341);F.tx(A,607,891,290,t[5],29);F.tx(A,607,891,324,t[6],20,s=())
  cl(A,462,379,720,415);F.tx(A,462,720,397,t[7],24,s=());cl(A,767,379,1025,415);F.tx(A,767,1025,397,t[8],24,s=())
  g.enc(b,tt,o,a,A);open('flout/%sPEN_EV_CLEX.CHK'%m,'wb').write(b)
  z=A[:660,:1540];q=z[...,:3]*(z[...,3:]/255.)+90*(1-z[...,3:]/255.);S.append(cv2.resize(q[...,::-1].astype('u1'),(1000,428),interpolation=cv2.INTER_AREA))
cv2.imwrite('m.jpg',np.vstack([np.hstack(S[:2]),np.hstack(S[2:])]))
