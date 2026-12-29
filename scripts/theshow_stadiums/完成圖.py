"""python 完成圖.py CODE… → $Z/w3/fin_CODE.jpg：成品（含觀眾、城市景）日間 4 角度＋夜間 2 角度"""
import sys,os;_a=sys.argv[1:];sys.argv=['x'];sys.path[:0]=['../球場預覽','../球場工具v2'];import scene as SC,cv2,numpy as np;from 裝球場 import ST;Z=os.environ['Z']
C=[((0,3,4),(0,14,-100),50),((0,38,45),(0,8,-90),62),((45,25,-30),(-60,12,-90),60),((-45,25,-30),(65,12,-90),60)]
for c in _a:
    n=ST[c][0];sp=open(f'輸出/SPECT_{n}.CHK','rb').read();P=[]
    for d,V in(('D',C),('N',[C[0],C[1]])):
        f=f'輸出/{d}{n}.CHK'
        if not os.path.exists(f):f=f'輸出/N{n}.CHK'
        s=SC.Scene(open(f,'rb').read(),sp);P+=[np.ascontiguousarray(s.render(*k,W=1000,H=480,night=d=='N')[...,2::-1]) for k in V];del s
    im=np.vstack([np.hstack(P[i:i+2]) for i in(0,2,4)]);cv2.putText(im,c,(12,45),0,1.4,(255,255,255),4);cv2.imwrite(f'{Z}/w3/fin_{c}.jpg',im,[1,88])
