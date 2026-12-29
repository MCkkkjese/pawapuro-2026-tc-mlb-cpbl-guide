"""python 休息室站位.py [寫] 球場…  休息室所有站位／坐位／出場點逐點檢查：腳下要有地板、頭上 1.9 公尺淨空、身體不卡牆。
不合格的移到最近的合格位置；坑裡沒有空間就排到坑前的場地上。出場點與過場定位點一律在場內（y=0）、往場內 8 公尺沒有牆。
只改 輸出/GDS*.CHK 的座標與 BENCH_POS 文字，長度不變。"""
import sys,re,os;_a=sys.argv;sys.argv=['x'];import numpy as np,gds,環境 as E;from 休息室鏡頭 import *;from 休息室定位 import near,KK,PH;sys.argv=_a
def ray(V,O,d,far=99.):
    """V 三角形；O (n,3) 起點；同方向 d → 最近距離"""
    A=V[:,0];e1=V[:,1]-A;e2=V[:,2]-A;p=np.cross(d,e2);det=(e1*p).sum(1);k=np.abs(det)>1e-9;A,e1,e2,p,det=A[k],e1[k],e2[k],p[k],det[k];o=np.full(len(O),far)
    for i,x in enumerate(O):
        t=x-A;u=(t*p).sum(1)/det;q=np.cross(t,e1);v=(q@d)/det;w=(e2*q).sum(1)/det;m=(u>=-1e-4)&(v>=-1e-4)&(u+v<=1.0001)&(w>1e-3)
        if m.any():o[i]=min(far,w[m].min())
    return o
UP=np.array([0,1.,0]);DN=-UP
class Pit:
    def __init__(s,W,d):
        c=W.mean(1);s.d=d;s.V=W[np.hypot(c[:,0]-d['c'][0],c[:,2]-d['c'][1])<d['half']+14];s.dir=[np.array([np.sin(a),0,np.cos(a)]) for a in np.arange(8)*np.pi/4]
    def floor(s,XZ):
        """由低往高找第一塊有 1.9 公尺淨空的地板（-1.9~0.15）→ y 或 nan"""
        r=np.full(len(XZ),np.nan)
        P=np.c_[XZ[:,0],np.full(len(XZ),1.0),XZ[:,1]]
        for top in(.35,-.35,-.9):   # 從不同高度往下找
            k=np.isnan(r)
            if not k.any():break
            q=P[k].copy();q[:,1]=top;f=top-ray(s.V,q,DN,9.);g=q.copy();g[:,1]=f+.12;h=ray(s.V,g,UP);ok=(f>-1.9)&(f<=.15)&(h>1.8);i=np.flatnonzero(k);r[i[ok]]=f[ok]
        return r
    def clear(s,XZ,y,rad=.33):
        m=np.full(len(XZ),9.)
        for h in(.55,1.3):
            for d in s.dir:m=np.minimum(m,ray(s.V,np.c_[XZ[:,0],y+h,XZ[:,1]],d,9.))
        return m>rad
def go(n,write):
    k='N' if n=='PFONE4' else 'D';g=G(open(f'{H}/輸出/{k}{n}.CHK','rb').read(),None);W=np.concatenate([g.V,g.F]).astype(float);D_=E.pits(np.concatenate([g.V[~g.cr[g.m]],g.F]).astype(float));p=f'輸出/GDS{n}.CHK';b=bytearray(open(p,'rb').read());N,t,q,A=E.table(bytes(b));A=A.copy();s=np.r_[0,np.cumsum(t)];L=len(b);bad=tot=field=0;PT={}
    for sg in(1,-1):
        d=D_[sg];P=PT[sg]=Pit(W,d);al=np.arange(-d['half']+.4,d['half']-.3,.5);fr=np.arange(d['back']+.3,d['front']+.05,.35);X=np.array([d['c']+d['u']*a+d['f']*f for a in al for f in fr]).reshape(-1,2);y=P.floor(X);i=np.flatnonzero(~np.isnan(y)&(y<-.2));i=i[P.clear(X[i],y[i])] if len(i) else i;pit=(X[i],y[i])
        # 場內排：由坑前緣往外找到平地、往場內 8 公尺沒牆
        F=[]
        to=lambda x:(lambda v:v/np.linalg.norm(v))(np.array([0,-20.])-x)
        for a in np.arange(-d['half']+.5,d['half']-.3,.8):
            for f in np.arange(.4,7,.4):
                x=d['c']+d['u']*a+d['f']*(d['front']+f);yy=P.floor(x[None])
                if abs(np.nan_to_num(yy[0],nan=9))>.12 or not P.clear(x[None],yy,.5)[0]:continue
                w=to(x);w=np.array([w[0],0,w[1]])
                if min(ray(P.V,np.array([[x[0],h,x[1]]]),w)[0] for h in(.35,.9,1.5))>8:F.append((a,f,*x));break
        P.F=F=np.array(F);assert len(F)>=4,(n,sg,'場內沒有空位',len(F))
        used=[]
        def pick(x,pool,ys,gap=.75):
            if not len(pool):return None
            dd=np.hypot(*(pool-x).T)
            for u in used:dd=np.where(np.hypot(*(pool-u).T)<gap,99,dd)
            j=dd.argmin();return None if dd[j]>12 else (pool[j],ys[j])
        for nm in N:
            z=slice(s[N.index(nm)],s[N.index(nm)+1]);side=1 if re.search('_h(_|$)|^h_|1st',nm) else -1
            if side!=sg:continue
            if re.match('[hv]_bench|bench_[hv]_',nm):
                used=[]
                for j in range(z.start,z.stop):
                    if A[j,1]<-1000:continue
                    x=A[j,[0,2]]/10;tot+=1;yy=P.floor(x[None]);good=not np.isnan(yy[0]) and P.clear(x[None],yy,.28)[0] and abs(yy[0]-A[j,1]/10)<.12 and all(np.hypot(*(x-u))>.5 for u in used)
                    if not good:
                        bad+=1;h=pick(x,*pit)
                        if h is None:h=pick(x,F[:,2:],np.zeros(len(F)),.6);field+=1
                        if h is None:h=(F[len(used)%len(F),2:],0.)
                        x=h[0];A[j,0],A[j,1],A[j,2]=x[0]*10,h[1]*10,x[1]*10
                    used.append(x)
            elif nm.startswith('benchexits'):
                m=z.stop-z.start;ii=np.linspace(len(F)-1,0,m+2)[1:-1].round().astype(int)
                for j,i in zip(range(z.start,z.stop),ii):A[j,[0,2]]=(F[i,2:]+d['f']*.4)*10;A[j,1]=0
    # 過場定位點：兩側都在場內、鏡頭看得到
    d=D_[1];sd={sg:near(g,D_[sg]['c']) for sg in(1,-1)};o=[]
    f=lambda a:[float(np.mean([view(sd[sg],a,x,k_,sg,2)[0] for k_ in KK for x in PH])) for sg in(1,-1)]
    for a in np.arange(-4,4.1,2):
        for e in(0,.8,1.6):
            r=[PT[sg].F for sg in(1,-1)];i=np.abs(r[0][:,0]-a).argmin();x=r[0][i,2:]+d['f']*(.8+e);ok=True
            for sg in(1,-1):
                z_=np.array([[x[0]*sg,x[1]]]);y=PT[sg].floor(z_);ok&=abs(np.nan_to_num(y[0],nan=9))<.12 and bool(PT[sg].clear(z_,y,.9)[0])
            if ok:v=f(x);o.append((max(v)+.01*abs(a)+.02*e,x,[round(q_,2) for q_ in v]))
    assert o,(n,'定位點找不到');o.sort(key=lambda x:x[0]);x=o[0][1];T=gds.text(bytes(b));old=[float(re.search(rb'BENCH_POS_'+k_+rb' ([-0-9.]+)',T)[1])/10 for k_ in(b'X',b'Z')]
    b[q:q+36*len(A)]=A.astype('<f4').tobytes()
    for k_,v in((b'X',x[0]),(b'Z',x[1])):
        m=re.search(rb'BENCH_POS_'+k_+rb' ([-0-9.]+)',T);z=f'{v*10:.12f}'[:len(m[1])].encode();assert abs(float(z)-v*10)<.1;b[32+m.start(1):32+m.end(1)]=bytes(c^0x5f for c in z)
    assert len(b)==L
    if write:open(p,'wb').write(b)
    print(n,'站位',tot,'原本不合格',bad,'改到場內',field,'坑內可站格',[len(PT[1].V)>0 and int(((~np.isnan(PT[sg].floor(np.array([D_[sg]['c']]))))).sum()) for sg in(1,-1)],'定位點',np.round(old,1).tolist(),'→',x.round(1).tolist(),'擋',o[0][2],flush=True)
if __name__=='__main__':
    w=sys.argv[1]=='寫'
    for n in sys.argv[1+w:]:go(n,w)
