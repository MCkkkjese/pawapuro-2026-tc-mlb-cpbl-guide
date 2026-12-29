"""第二輪：推近後在任一球場仍被擋的鏡頭 → 被擋的影格停在最近的好影格；整支都擋 → 繞著人物換方向找乾淨位置"""
import sys,os,pickle,struct,numpy as np;from 過場檢查 import *;from 修過場鏡頭 import dolly,ok
from concurrent.futures import ProcessPoolExecutor
Z=os.environ['Z'];A='ATL NYY BOS LAD SF PHI NYM SD SEA HOU LAA BAL COL CHC ARZ'.split()
def G_(c):return geom(c)[0]
if __name__=='__main__':
    with ProcessPoolExecutor(4) as e:TS=list(e.map(G_,A))
    D=pickle.load(open(CD+'/cams.pkl','rb'));N=pickle.load(open(Z+'/newcams.pkl','rb'));P=ThreadPoolExecutor(8)
    def worst(F,g):   # F n×7 → 每格在 15 座×左右鏡射中最壞的遮擋
        r=list(P.map(lambda a:[x[0] for x in bad(a[0],F,a[1],range(len(F)))],[(T,m) for T in TS for m in(1,-1)]));return np.where(g,np.max(r,0),0)
    left=[];chg=[]
    for k,F in N.items():
        js=frames(F,21);g=ok(D[k][js]);w=worst(F[js],g)
        if w.max()<=.05:continue
        o=D[k][js].astype(float);good=w<=.05;best=None
        if good.mean()>=.35:
            idx=np.array([np.flatnonzero(good)[np.abs(np.flatnonzero(good)-i).argmin()] for i in range(len(js))]);X=F[js][idx].astype(float);kind='停格'
        else:
            q=o.copy();t=o[:,3:6].copy();t[:,2]=np.minimum(t[:,2],60);r=o[:,:3]-o[:,3:6];d=np.maximum(np.linalg.norm(r,axis=1),10);sz=np.tan(np.radians(o[:,6])/2)*d
            for dist in(110,80,60,45):
                for a in(0,25,-25,50,-50,80,-80,110,-110,140,-140,180):
                    c,s=np.cos(np.radians(a)),np.sin(np.radians(a));u=r[0]/d[0];v=np.array([c*u[0]+s*u[2],np.clip(u[1],.05,.35),-s*u[0]+c*u[2]]);v/=np.linalg.norm(v);X=q.copy();dd=np.minimum(d,dist);X[:,3:6]=t;X[:,:3]=t+v*dd[:,None];X[:,1]=np.maximum(X[:,1],6);X[:,6]=np.maximum(o[:,6],np.minimum(np.degrees(2*np.arctan(sz/dd)),55));m=worst(X,g).max()
                    if best is None or m<best[0]-.01:best=(m,X,f'換位 {dist/10}m {a}°')
                    if m<=.03:break
                if best[0]<=.03:break
            _,X,kind=best
        n=len(F);Y=np.stack([np.interp(np.arange(n),js,X[:,i]) for i in range(7)],1).astype('<f4');w2=worst(Y[js],g).max();N[k]=Y;chg.append((k,kind,round(float(w.max()),2),round(float(w2),2)))
        if w2>.05:left.append(k)
    import rdblib;by={}
    for k in N:by.setdefault(k.split(':')[0],[]).append(k)
    for f,ks in by.items():
        b=bytearray(open(f'{H}/輸出/鏡頭/{f}.CHK','rb').read())
        for k in ks:q=b.find(k.split(':')[1].encode()+b'CAM\0\0');b[q+20:q+20+len(N[k])*28]=N[k].astype('<f4').tobytes()
        open(f'{H}/輸出/鏡頭/{f}.CHK','wb').write(b)
    pickle.dump(N,open(Z+'/newcams2.pkl','wb'));print(*chg,sep='\n');print('仍被擋',left)
