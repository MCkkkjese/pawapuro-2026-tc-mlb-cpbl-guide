# 頒獎／紀錄頁：各聯盟獎項與系列賽名稱 → flout/
import sys;sys.path.insert(0,'.')
import flcard as F,lgimg as g,txlib,numpy as np,cv2,圖檔 as G
S=dict(color=(255,250,225),strokes=[(7,(236,190,20)),(4.5,(120,45,30))])
W=lambda e:dict(color=(255,255,255),strokes=[(9,e),(6,(90,50,25))])
N={'M':('國家聯盟','美國聯盟','賽揚獎','世界大賽','季後系列賽'),'C':('中華職棒','中華職棒','投手獎','台灣大賽','季後挑戰賽'),'F':('第一聯盟','第二聯盟','投手獎','總冠軍賽','季後系列賽')}
o=[]
for m,(q,p,sw,js,cs) in N.items():
  b=bytearray(G.read(F.D,'REC_VOTELIST.CHK'));L=list(txlib.locate(b))
  t,of=L[2];a=g.dec(b,t,of);A=a.copy()
  g.put(A,(4,64,80,100),q,20,**S);g.put(A,(4,114,80,150),p,20,**S)
  g.put(A,(14,218,190,290),sw,56,**S);g.put(A,(78,374,284,440),js,48,**S);g.put(A,(146,446,330,512),'打者獎',52,**S)
  g.enc(b,t,of,a,A);z=[A]
  t,of=L[3];a=g.dec(b,t,of);A=a.copy();T=dict(color=(255,255,255),strokes=[(4,(215,60,80))]);T2=dict(color=(255,255,255),strokes=[(4,(0,90,200))])
  c=a[68:128,88:168].copy();A[65:130,84:171]=0;cv2.rectangle(A,(92,70),(164,125),(222,72,92,255),-1);cv2.rectangle(A,(89,73),(167,122),(222,72,92,255),-1);k=A.copy();g.put(k,(90,70,166,126),sw[:2],38,**T);M=k[70:126,90:166];al=M[...,3:]/255.;A[70:126,90:166]=(M*al+A[70:126,90:166]*(1-al)+.5).astype('u1')
  A[134:190,90:166]=a[140:141,90:166];k=A.copy();g.put(k,(90,134,166,190),'打者',38,**T2);M=k[134:190,90:166];al=M[...,3:]/255.;A[134:190,90:166]=(M*al+A[134:190,90:166]*(1-al)+.5).astype('u1');A[134:190,90:166,3]=255
  g.enc(b,t,of,a,A);z.append(cv2.resize(A,(512,512)));open('flout/'+m+'REC_VOTELIST.CHK','wb').write(b)
  b=bytearray(G.read(F.D,'REC_NS.CHK'));t,of=list(txlib.locate(b))[3];a=g.dec(b,t,of);A=a.copy()
  for y,s,e in((12,cs,(160,245,220)),(118,q+'紀錄',(160,245,220)),(228,cs,(165,210,255)),(334,p+'紀錄',(165,210,255))):g.put(A,(20,y,548,y+102),s,78,**W(e))
  g.put(A,(120,628,620,732),js+'紀錄',74,**W((255,225,0)))
  g.enc(b,t,of,a,A);z.append(cv2.resize(A,(512,512)));open('flout/'+m+'REC_NS.CHK','wb').write(b)
  Z=np.hstack(z)/1.;o.append((Z[...,:3]*(Z[...,3:]/255)+90*(1-Z[...,3:]/255))[...,::-1].astype('u1'))
cv2.imwrite('m3.jpg',np.vstack(o)[::1,::1])
