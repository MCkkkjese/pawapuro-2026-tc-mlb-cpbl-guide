# 計分板每隊 64×64 字圖（SCOREBOARD.CHK）：大聯盟改三字母縮寫、中職改一字簡稱（含第二份隊伍 0x3d～0x9x）
import sys;sys.path.insert(0,'.')
import lgimg as g,txlib,numpy as np,cv2,abbr,patch_ab2,io,contextlib
def nm(i):
  for lo,n,l in((0x1f,0x17,'N'),(0x3a,0x49,'S'),(0x83,0x65,'F'),(0x36,4,'E'),(0xf5,0x11,'R'),(0x112,15,'A'),(0x121,6,'J')):
    if 0<=i-lo<n:return 'TEX_%s%02d'%(l,i-lo)
s=io.StringIO()
with contextlib.redirect_stdout(s):patch_ab2.patches(1)
D={i:v[1] for i,v in eval(s.getvalue().split(' ',1)[1]).items()};D.update({i:v[0] for i,v in abbr.N.items()})
src=g.L.read('SCOREBOARD.CHK');b=bytearray(src);T=list(txlib.locate(src));K={src[t['chunk']:t['chunk']+8].split(b'\0')[0].decode():k for k,(t,o) in enumerate(T)}
def box(k):
  a=g.dec(src,*T[k]);y,x=np.nonzero(a[...,3]>40);return a,x.min(),x.max()+1,y.min(),y.max()+1
print('KOR',box(K['TEX_N07'])[1:],'日',box(K['TEX_A07'])[1:],a:=None)
S=[]
for i,t in sorted(D.items()):
  k=K[nm(i)];a=g.dec(src,*T[k]);A=a.copy();A[:]=0;A[...,:3]=a[0,0,:3]
  if len(t)==1:g.put(A,(2,1,48,47),t,42,(255,255,255),[],None,'c','黑')
  else:
    big=np.zeros((64,220,4),np.uint8);g.put(big,(0,0,220,64),t,50,(255,255,255),[],None,'c','黑');y,x=np.nonzero(big[...,3]>40);q=big[y.min():y.max()+1,x.min():x.max()+1,3]
    w=min(48,q.shape[1]);q=cv2.resize(q,(w,44),interpolation=cv2.INTER_AREA);A[2:46,(48-w)//2:(48-w)//2+w]=np.dstack([np.full_like(q,255)]*3+[q])
  g.enc(b,*T[k],a,A);z=g.dec(bytes(b),*T[k]);S.append(cv2.resize((z[...,:3]*(z[...,3:]/255.)+70*(1-z[...,3:]/255.)).astype(np.uint8),(96,96)))
assert len(b)==len(src);open('lgput/SCOREBOARD.CHK','wb').write(b)
while len(S)%12:S.append(S[0]*0)
cv2.imwrite('m.jpg',np.vstack([np.hstack(S[i:i+12]) for i in range(0,len(S),12)]));print(len(D),T[37][0])
