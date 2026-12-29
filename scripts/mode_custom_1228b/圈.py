import sys,os;H0='/Volumes/威中Mac/實況野球2026/TheShow球場';os.chdir(H0);sys.path[:0]=['.','../libs','../球場工具v2','../球場預覽','反組譯'];sys.argv=['x']
import json,struct,numpy as np;M=open('/Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b/ios/Tbak/main.patched.bin.new','rb').read();R={};from 找出入口 import rays,G,H
from 裝球場 import ST
for c,v in ST.items():
    n=v[0];g=G(open(f'{H}/輸出/D{n}.CHK','rb').read(),None);W=np.concatenate([g.V[~g.cr[g.m]],g.F]).astype(float);cc=W.mean(1);W=W[np.hypot(cc[:,0],cc[:,2])<40];a=np.radians(np.arange(0,360,20));B=[]
    for k in range(25):
        x,_,z=[v/10 for v in struct.unpack_from('<3f',M,0x42faed0+24*k)];o=[]
        for q in(1,-1):
            O=np.array([[x*q,y,z] for y in(.4,1.) for _ in a]);Q=np.array([[np.sin(t),0,np.cos(t)] for y in(.4,1.) for t in a]);o.append(float(rays(W,O,Q,9.).min()))
        B.append((min(o)>=1.6 and (k==13),min(min(o),1.6)-np.hypot(x-12.8,z-5.8)*.15,k,round(x,1),round(z,1),round(min(o),1)))
    b=max(B);R[n]=b[2];print(c,b[2:],end=' ')
json.dump(R,open('/Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b/cz/圈.json','w'))
