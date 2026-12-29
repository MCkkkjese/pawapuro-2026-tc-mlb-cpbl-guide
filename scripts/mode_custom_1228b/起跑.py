# 起跑.py：25 座的演出起跑位置（左右共用一筆、鏡射）：起點在兩邊休息室前緣附近、周圍 1 公尺淨空、往投手丘方向 26 公尺不穿牆
import sys,json,os;H0='/Volumes/威中Mac/實況野球2026/TheShow球場';os.chdir(H0);sys.path[:0]=['.','../libs','../球場工具v2','../球場預覽','反組譯'];sys.argv=['x']
import numpy as np;from 找出入口 import rays,G,H
from 裝球場 import ST
Z='/Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b';D=12.5;R={}
for c,v in ST.items():
    n=v[0];k='N' if n=='PFONE4' else 'D';g=G(open(f'{H}/輸出/{k}{n}.CHK','rb').read(),None);W=np.concatenate([g.V[~g.cr[g.m]],g.F]).astype(float)
    cc=W.mean(1);W=W[(np.hypot(cc[:,0],cc[:,2])<62)&(W[...,1].max(1)>.15)&(W[...,1].min(1)<2.2)];M=W*np.array([-1,1,1.]);W=np.concatenate([W,M])  # 兩邊疊在一起
    J=json.load(open(f'反組譯/定點_{n}.json'));P=[]
    for s,m in(('1',1),('-1',-1)):b=np.array(J[s]['bench']);b=b[b[:,1]>-4][:,[0,2]]*(m,1);P.append(np.r_[b,[np.array(J[s]['anchor'])[[0,2]]*(m,1)]])
    c0=(P[0].mean(0)+P[1].mean(0))/2;C=[]
    for x in np.arange(c0[0]-14,c0[0]+7,.8):
        for z in np.arange(c0[1]-10,c0[1]+9,.8):
            S=np.array([x,z]);q=max(np.hypot(*(p-S).T).min() for p in P);C.append((q,x,z))
    C.sort();best=None
    for q,x,z in C:
        if best and q>best[0]:break
        a=np.radians(np.arange(0,360,30));O=np.array([[x,y,z] for y in(.4,.9) for _ in a]);Q=np.array([[np.sin(t),0,np.cos(t)] for y in(.4,.9) for t in a])
        if rays(W,O,Q,1.05).min()<1.04:continue
        h0=np.degrees(np.arctan2(-x,-14-z))%360
        for dh in(0,6,-6,12,-12,18,-18,26,-26,34,-34):
            t=np.radians(h0+dh);d=np.array([np.sin(t),np.cos(t)]);p=np.array([-d[1],d[0]]);O=[[x+p[0]*e,y,z+p[1]*e] for y in(.3,.8,1.4) for e in(-.5,0,.5)]
            if rays(W,np.array(O),np.array([[d[0],0,d[1]]]*9),26.).min()>25.9:
                s=q+abs(dh)/20
                if not best or s<best[0]:best=(s,x,z,(h0+dh)%360,q)
                break
    if not best:print(c,n,'找不到');continue
    s,x,z,h,q=best;t=np.radians(h);E=np.array([x,z])+D*np.array([np.sin(t),np.cos(t)])
    R[c]=dict(id=n,S=[x,z],h=h,E=E.tolist());print(c,n,'起點 %.1f %.1f 離休息室 %.1f 朝向 %d 放置 %.1f %.1f'%(x,z,q,h,*E),flush=True)
json.dump(R,open(Z+'/cz/起跑.json','w'))
