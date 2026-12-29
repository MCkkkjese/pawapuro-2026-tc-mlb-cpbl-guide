import sys,re;sys.path.insert(0,'.')
import numpy as np,cv2;from obox import V,B;from dec import *;from live import Live
A=Live(orig=True);L=Live();K=re.compile('ドーム|スタジアム|球場|フィールド|パーク|甲子園|アリーナ|グラウンド')
o=[];a=A.read('PEN_MAIN_MENU.CHK');b=L.read('PEN_MAIN_MENU.CHK')
for m,r in V.items():
  if r[0]=='PEN_MAIN_MENU.CHK' and 200<r[2] and r[3]<200 and any(K.search(x[0]) for x in B.get(m,[])):
    t=np.zeros((56,100,3),np.uint8)+255;cv2.putText(t,m[:6],(2,30),0,.5,(200,0,0),1);f=lambda x:cv2.resize(flat(decode(x,r)),(380,56),interpolation=cv2.INTER_AREA);o.append(np.hstack([t,f(a),f(b)]))
print(len(o))
while len(o)%2:o.append(o[0]*0)
n=len(o)//2;cv2.imwrite('/Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b/st.png',np.hstack([np.vstack(o[:n]),np.vstack(o[n:])])[...,::-1])
