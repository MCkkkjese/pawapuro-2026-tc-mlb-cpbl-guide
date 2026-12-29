"""python 牆面比對.py 新目錄 舊目錄 CODE… → $Z/w3/wall_CODE.jpg：站在外野看牆面廣告（左、中左、右）；上排舊、下排新"""
import sys,os;A,B,*_a=sys.argv[1:];sys.argv=['x'];sys.path[:0]=['../球場預覽','../球場工具v2'];import scene as SC,cv2,numpy as np;from 裝球場 import ST;Z=os.environ['Z']
C=[((-38,3,-62),(-62,5,-88),50),((0,4,-75),(-6,9,-122),55),((38,3,-62),(62,5,-88),50)]
for c in _a:
    n=ST[c][0];P=[]
    for d in(B,A):
        f=f'{d}/D{n}.CHK';f=f if os.path.exists(f) else f'{d}/N{n}.CHK';s=SC.Scene(open(f,'rb').read(),open(f'{d}/SPECT_{n}.CHK','rb').read());P.append(np.hstack([np.ascontiguousarray(s.render(*k,W=960,H=540,night=False)[...,2::-1]) for k in C]));del s
    im=np.vstack(P);cv2.putText(im,c+' OLD',(12,40),0,1.2,(0,255,255),3);cv2.putText(im,'NEW',(12,580),0,1.2,(0,255,255),3);cv2.imwrite(f'{Z}/w3/wall_{c}.jpg',im,[1,90])
