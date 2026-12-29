import sys,os,re;sys.path.insert(0,'.');os.environ['LIVE_RDI']='/Volumes/威中Mac/實況野球2026/TheShow球場/備份_1224_034121/RES00.RDI'
import numpy as np,cv2;from work import V;from dec import *;from live import Live
del os.environ['LIVE_RDI'];A=Live(orig=True);B=Live()
R=[r for r in V.values() if re.match(r'(PEN_|LIFE_|VERSUS_|CMP_|G2D_|.*)ST_NAME',r[0]) and 256<=r[2]<=1100 and r[3]<=200]
print(len(R),sorted({r[0] for r in R}));o=[]
for r in sorted(R):
  i=[]
  for L in(A,B):
    b=L.read(r[0]);i.append(cv2.resize(flat(decode(b,r)),(420,60),interpolation=cv2.INTER_AREA))
  t=np.zeros((60,170,3),np.uint8)+255;cv2.putText(t,r[0][:-4][-14:],(2,20),0,.45,(0,0,0),1);cv2.putText(t,r[-1][:6]+' '+r[1][8:18],(2,45),0,.42,(200,0,0),1);o.append(np.hstack([t,*i]))
while len(o)%2:o.append(o[0]*0)
n=len(o)//2;cv2.imwrite(Z:='/Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b/st.png',np.hstack([np.vstack(o[:n]),np.vstack(o[n:])])[...,::-1]);print(n)
