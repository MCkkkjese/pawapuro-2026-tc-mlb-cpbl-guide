"""python 遠景圖.py CODE… → $Z/w3/far_CODE.jpg：只看城市景與球場接合處（日 3、夜 1）"""
import sys,os;_a=sys.argv[1:];sys.argv=['x'];sys.path[:0]=['../球場預覽','../球場工具v2'];import scene as SC,cv2,numpy as np;from 裝球場 import ST;Z=os.environ['Z']
C=[((0,3,4),(0,14,-100),62),((45,25,-30),(-60,14,-90),62),((-45,25,-30),(65,14,-90),62)]
for c in _a:
    n=ST[c][0];P=[]
    for d,V in(('D',C),('N',C[2:])):
        s=SC.Scene(open(f'輸出/{d}{n}.CHK','rb').read());P+=[np.ascontiguousarray(s.render(*k,W=800,H=400,night=d=='N')[...,2::-1]) for k in V];del s
    im=np.vstack([np.hstack(P[:2]),np.hstack(P[2:])]);cv2.putText(im,c,(12,45),0,1.4,(255,255,255),4);cv2.imwrite(f'{Z}/w3/far_{c}.jpg',im,[1,86])
