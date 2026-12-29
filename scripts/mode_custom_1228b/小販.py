"""python 小販.py CODE…  走道小販的路線：腳下沒看台或旁邊沒座位的整塊收到地底。讀 輸出/SPECT_*.CHK → $Z/小販/"""
import sys,os;Z='/Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b';H='/Volumes/威中Mac/實況野球2026/TheShow球場';_a=sys.argv[1:];sys.argv=['x'];os.chdir(H);sys.path[:0]=[H,H+'/../球場工具v2',H+'/../libs',H+'/../球場預覽']
import struct,numpy as np
from 滿座 import solid,MULTI,ST,J,支撐
def run(c):
    s=ST[c][0];b=bytearray(open(f'輸出/SPECT_{s}.CHK','rb').read());nb,ns,n3=struct.unpack_from('<HHI',b,0x64);S0=0x6c+nb*0x8c;t0=S0+ns*28
    P=np.frombuffer(bytes(b),'<f4',ns*7,S0).reshape(ns,7)[:,:3].astype(float);P=P[P[:,1]>-100]
    F=np.frombuffer(bytes(b),'<f4',n3*22,t0).reshape(n3,22).copy();I=np.frombuffer(bytes(b),'<u2',n3*44,t0).reshape(n3,44);C=np.frombuffer(bytes(b),'u1',n3*88,t0).reshape(n3,88)
    par=list(range(n3))
    def fd(x):
        while par[x]!=x:par[x]=par[par[x]];x=par[x]
        return x
    for i in range(n3):
        for c0,cb in((16,64),(24,65)):
            for k in range(C[i,cb]):par[fd(i)]=fd(int(I[i,c0+k])//2)
    r=np.array([fd(i) for i in range(n3)])
    B=J.Body(open(f'輸出/D{s}.CHK','rb').read());V=np.concatenate([solid(B),*MULTI])
    m=F[:,:6].reshape(-1,2,3).astype(float);q=np.stack([m[:,0],m.mean(1),m[:,1]],1);ok=支撐.ok(q.reshape(-1,3),V,.9,.5).reshape(-1,3).all(1);A=q.reshape(-1,3);d=np.concatenate([np.sort(np.linalg.norm(A[i:i+300,None]-P[None],axis=2),1)[:,5] for i in range(0,len(A),300)]);near=(d.reshape(-1,3)<2.6).all(1);g=ok&near;hid=0
    for u in np.unique(r):
        w=r==u
        if g[w].mean()<.999:F[w,1]-=40;F[w,4]-=40;hid+=int(w.sum())
    for i in range(n3):b[t0+i*88:t0+i*88+28]=F[i,:7].astype('<f4').tobytes()
    os.makedirs(Z+'/小販',exist_ok=True);open(f'{Z}/小販/SPECT_{s}.CHK','wb').write(b);print(c,'路段',n3,'塊',len(np.unique(r)),'腳下有台',round(ok.mean(),2),'旁有座',round(near.mean(),2),'收掉',hid,flush=True)
if __name__=='__main__':
    for c in _a:run(c)
