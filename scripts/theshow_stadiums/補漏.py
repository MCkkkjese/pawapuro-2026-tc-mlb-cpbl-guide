"""python 補漏.py 量|寫 底檔名…  看台碰撞.py 的加強版：漏球處直接用「看得到的那塊面」（加上共邊的鄰面）當碰撞，不用 5 公尺方塊；
16 個角度偏移輪流測到整輪都不漏，最後用另一組角度重驗。標竿照標竿材質。內野格不動（build 內建檢查）"""
import sys,os;_v=sys.argv;sys.argv=['x'];from 看台碰撞 import *;sys.argv=_v;import time
CAP=int(os.environ.get('CAP',330000));OF=[.5*0,1,.5,1.5,.25,1.25,.75,1.75,.125,1.125,.625,1.625,.375,1.375,.875,1.875]
import 看台碰撞 as K_;_w=K_.walls;SIMP=dict(AZUMA=(.12,4.6),IRIS=(.12,4.6),KASENJIKI=(.06,3.1));   # 只有空間不夠的三座精簡界外牆線；其他座精簡會讓界外多漏
MXC=590
def _dp(L,tol=.12,gap=4.6):
    """界外牆線：直線段少取幾點（誤差 .12 公尺內、間距不超過 4.6 公尺），省下的空間拿來補洞"""
    o=[L[0]];i=0
    while i<len(L)-1:
        j=i+1
        while j+1<len(L):
            a,b=np.array(L[i]),np.array(L[j+1]);d=b[:2]-a[:2];l=np.hypot(*d)
            if l>gap:break
            ok=all(abs(d[0]*(q[1]-a[1])-d[1]*(q[0]-a[0]))/max(l,1e-6)<tol and abs(q[2]-(a[2]+(b[2]-a[2])*np.hypot(q[0]-a[0],q[1]-a[1])/max(l,1e-6)))<.2 for q in L[i+1:j+1])
            if not ok:break
            j+=1
        o.append(L[j]);i=j
    return o
def walls2(n,rs,zc):
    A,F,B=_w(n,rs,zc);return (_dp(A,*SIMP[n]),F,_dp(B,*SIMP[n])) if n in SIMP else (A,F,B) 
K_.walls=walls2
if os.environ.get('FINE'):OF=OF+[x+.0625 for x in OF]
if os.environ.get('MORE'):OF=[x+d for d in(0,.0625,.03125,.09375) for x in OF[:16]]
if os.environ.get('MORE')=='2':OF=[.015625,.515625,1.015625,1.515625,.046875,.546875,1.046875,1.546875]+OF   # 第二輪：連重驗用過的角度也補，換全新的角度重驗
NO=len(OF);RV=(.078125,.578125,1.078125,1.578125,.109375,.609375,1.109375,1.609375) if os.environ.get('MORE')=='2' else (.03125,.53125,1.03125,1.53125) if os.environ.get('FINE') else (.015625,.515625,1.015625,1.515625,.046875,.546875,1.046875,1.546875) if os.environ.get('MORE') else (.0625,.5625,1.0625,1.5625)
def faces(L,V,K,ends):
    """漏點的三角形＋共邊且同方向的鄰面；已補過的不重複"""
    o=[]
    for a,T,az,f in L:
        if T is None:continue
        n=np.cross(T[1]-T[0],T[2]-T[0]);l=np.linalg.norm(n)
        if l<1e-6:continue
        n/=l;C=[T];s=(np.abs(V[:,:,None]-T[None,None]).max(3)<.02).any(2).sum(1);w=np.flatnonzero(s==2)
        for q in V[w][:3]:
            m=np.cross(q[1]-q[0],q[2]-q[0]);k=np.linalg.norm(m)
            if k>1e-6 and abs(m@n)/k>.9:C.append(q)
        for q in C:
            key=tuple(np.round(np.sort(q,axis=0),2).ravel())
            if key in K:continue
            K.add(key);m=np.cross(q[1]-q[0],q[2]-q[0]);m/=np.linalg.norm(m);c=q.mean(0);r=q
            if m@(c-[0,8,0])>0:r=q[[0,2,1]];m=-m
            if abs(m[1])>.6 and m[1]<0:r=r[[0,2,1]];m=-m
            pole=np.ptp(q[:,[0,2]],axis=0).max()<1.3 and min(np.hypot(c[0]-e[0],c[2]+e[1] if e[1]>0 else c[2]-e[1]) for e in ends)<3
            o.append((*[tuple(x*10) for x in r],18 if pole else 22,tuple(m)))
    return o
def edge(b,zl):
    """判定格子的左右與後方邊界擋牆（和原本最外圈擋牆同材質 13）：界外高飛球不會飛出格子掉到看台底下"""
    lo=np.array(struct.unpack_from('<6f',b,0x24))/10;x=lo[3]-1.;z0=lo[2]+1.;o=[];Zs=np.linspace(zl,z0,13);Xs=np.linspace(-x,x,17)
    for a,c in zip(Zs[:-1],Zs[1:]):
        OA._add_wall_quad(o,-x,-a,-x,-c,-.5,300.,13);OA._add_wall_quad(o,x,-c,x,-a,-.5,300.,13)
    for a,c in zip(Xs[:-1],Xs[1:]):OA._add_wall_quad(o,c,-z0,a,-z0,-.5,300.,13)   # 這個函式的 z 要反號
    return o
def run(n,wr):
    t0=time.time();V=solid(n);rs=R(V);k=np.hypot(V[...,0].mean(1),V[...,2].mean(1))<190;v=V[k&(V[...,2].min(1)<-15)];rv=R2(v);F=np.load(f'{H}/輸出/牆_{n}.npy');ends=(F[0],F[-1]);ex=[];K=set();B0=build(n,rs);b=B0[0];zl=-B0[2];s0=len(b);ex=edge(b,zl);b=build(n,rs,ex)[0];h=[];z=0;full=0;TR={};key=lambda x:tuple(np.round(x[0],0));w_=lambda L:[x for x in L if TR.get(key(x),0)<3]   # 同一點補三次還漏＝在不能動的內野格裡，放棄
    for i in range(4*NO):
        L,t=leaks(rv,R2(cells(b)),OF[i%NO]);L=w_(L);h.append(len(L))
        if L:
            L.sort(key=lambda x:-x[3])
            for x in L:TR[key(x)]=TR.get(key(x),0)+1
            f1=[x for x in L if TR[key(x)]==1];f2=[x for x in L if TR[key(x)]>1 and x[1] is not None];e=faces(f1,v,K,ends)+patch(f2)   # 第二次還漏＝球擦到兩片面的接縫，補小方塊
            if not e and any(x[1] is not None for x in L):e=patch([x for x in L if x[1] is not None])   # 同一塊已補還漏：退回小方塊
            r_=build(n,rs,ex+e);bad=lambda r:len(r[0])>CAP or r[3]>max(MXC,B0[3])
            while bad(r_) and len(e)>1:e=e[:len(e)//2];r_=build(n,rs,ex+e)
            nb=r_[0]
            if bad(r_):full+=1;z+=1
            else:ex+=e;b=nb;z=0
        else:z+=1
        if z>=NO:break
    r=[];tot=0;skip=0
    for o in RV:L,t=leaks(rv,R2(cells(b)),o);tot+=t;nz_=len(L);L=[x for x in L if x[0][2]<zl-.6];skip+=nz_-len(L);r+=[(round(float(x[2]),2),x[3]) for x in L]
    raw,mx=build(n,rs,ex)[1::2];d=test(b,V,n);print(n,'內野界線z',round(zl,1),'大小',s0,'→',len(b),'最多一格',mx,'補面',len(ex),'每輪',h,'滿',full,'｜重驗漏',len(r),'/',tot,r[:8],'內野格（不可動）',skip,'舊測',d[0],'/',d[1],round(time.time()-t0),'秒',flush=True)
    if wr:open(f'{H}/輸出/C{n}.CHK','wb').write(b)
    return b
if __name__=='__main__':
    for n in sys.argv[2:]:run(n,sys.argv[1]=='寫')
