"""1224c 共用：遠景環景天空、看台後移後的蓋頂、水泥地板與底板、球場座標表（休息區、攝影機、燈光）"""
import sys,os,re,struct,numpy as np,cv2
H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H,H+'/../libs',H+'/../球場預覽']
import scene as SC
CT=np.array([0,0,-50.]);RN,RD=240.,420.    # 近景半徑、環景半徑（都以內野後方為中心）
ar=lambda p:np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)/2
def sub(g,k):return dict(g,**{t:g[t][k] for t in('pos','norm','uv')})
def halve(A,m,rounds=9):
    """m(A)→要再切的三角形"""
    done=[]
    for _ in range(rounds):
        k=m(A);done.append(A[~k]);A=A[k]
        if not len(A):break
        e=np.linalg.norm(A[:,[1,2,0],:3]-A[:,[0,1,2],:3],axis=2);k=e.argmax(1);i=np.arange(len(A));a,b,c=A[i,k],A[i,(k+1)%3],A[i,(k+2)%3];q=(a+b)/2;A=np.concatenate([np.stack([a,q,c],1),np.stack([q,b,c],1)])
    return np.concatenate(done+[A])
pk=lambda g:np.concatenate([g['pos'],g['norm'],g['uv']],2).astype(float)
def up(g,A):return dict(g,pos=A[...,:3].astype('f4'),norm=A[...,3:6].astype('f4'),uv=A[...,6:8])
def comps(V):
    """相連的三角形編成一組"""
    q=np.round(V.reshape(-1,3)/.02).astype(np.int64);_,i=np.unique(q,axis=0,return_inverse=True);i=i.reshape(-1,3);L=np.arange(i.max()+1)
    while 1:
        m=L[i].min(1);N=L.copy()
        for k in range(3):np.minimum.at(N,i[:,k],m)
        N=N[N]
        if (N==L).all():return L[i[:,0]]
        L=N
def split(gs):
    """近景（真 3D）與遠景（烘成環景）分開；一棟建築不拆開，只有大片地面才切"""
    n=[len(g['pos']) for g in gs];P=np.concatenate([g['pos'] for g in gs]).astype(float);r=np.hypot(P[...,0]-CT[0],P[...,2]-CT[2]);cls=np.where(r.mean(1)>RN,1,0);cutme=np.zeros(len(P),bool);k=np.flatnonzero(r.max(1)>120)
    if len(k):
        L=comps(P[k]);u,j=np.unique(L,return_inverse=True);lo=np.full((len(u),3),1e9);hi=-lo;rn=np.full(len(u),1e9);rx=np.zeros(len(u));np.minimum.at(lo,j,P[k].min(1));np.maximum.at(hi,j,P[k].max(1));np.minimum.at(rn,j,r[k].min(1));np.maximum.at(rx,j,r[k].max(1))
        ext=np.maximum(hi[:,0]-lo[:,0],hi[:,2]-lo[:,2]);mid=np.hypot((lo[:,0]+hi[:,0])/2-CT[0],(lo[:,2]+hi[:,2])/2-CT[2]);w=(rn<RN)&(rx>RN);whole=(ext<170)&(rx<RD-15);cls[k]=np.where(w[j],np.where(whole[j],(mid[j]>RN+25)*1,cls[k]),(rn[j]>=RN)*1);cutme[k]=w[j]&~whole[j]
    near=[];far=[];o=np.r_[0,np.cumsum(n)]
    d=lambda p:np.hypot(p[...,0]-CT[0],p[...,2]-CT[2])
    def cross(A):r=d(A[...,:3]);e=np.linalg.norm(A[:,[1,2,0],:3]-A[:,[0,1,2],:3],axis=2).max(1);return (r.min(1)<RN)&(r.max(1)>RN+12)&(e>14)
    for i,g in enumerate(gs):
        c=cls[o[i]:o[i+1]];x=cutme[o[i]:o[i+1]];A=pk(g);N=[A[(c==0)&~x]];F=[A[(c==1)&~x]]
        if x.any():B=halve(A[x],cross);f=d(B[...,:3].mean(1))>RN;N.append(B[~f]);F.append(B[f])
        N=np.concatenate(N);F=np.concatenate(F)
        if len(N):near.append(dict(up(g,N),far=False))
        if len(F):far.append(dict(up(g,F),far=True))
    return near,far
class Q(SC.Scene):
    def __init__(s,gs):
        s.V=[];s.mt=[];s.mats=[];s.names=[];s.tn=[];s.img=[];s.keep=[];s.crowd=0
        for i,g in enumerate(gs):
            A=np.zeros((len(g['pos']),3,12),'<f4');A[...,:3]=g['pos'];A[...,3:6]=g['norm'];A[...,6:8]=g['uv'];s.V.append(A);s.mt.append(np.full(len(A),i,'<i4'));s.mats.append([i,-1,int(bool(g['alpha'])),0]);s.names.append(str(g['key']));s.tn.append(g['names'][0]);s.img.append(np.ascontiguousarray(g['img'][...,:4]))
        import ctypes
        s.V=np.concatenate(s.V);s.mt=np.concatenate(s.mt);s.mats=np.array(s.mats,'<i4');s.T=(SC.Tex*len(s.img))()
        for i,a in enumerate(s.img):q=SC.mips(a);b=np.concatenate([z.reshape(-1) for z in q]).astype(np.uint8);s.keep.append(b);s.T[i]=SC.Tex(b.ctypes.data,a.shape[1],a.shape[0],len(q))
W0,HS=2048,480
def clouds(seed,w0,h):
    ov=w0//12;w=w0+ov;r=np.random.RandomState(seed);o=np.zeros((h,w),'f4');a=1.
    for k in(4,8,16,32,64):
        n=r.rand(max(2,k//3)+1,k*2);n=np.c_[n,n[:,:1]];o+=a*cv2.resize(n.astype('f4'),(w+w//(2*k),h),interpolation=cv2.INTER_CUBIC)[:,:w];a*=.55
    k=np.linspace(0,1,ov,dtype='f4')[None];o[:,:ov]=o[:,:ov]*k+o[:,w0:]*(1-k);o=o[:,:w0]
    o=(o-o.mean())/o.std();return np.clip((o-.75)/1.5,0,1)**1.2
def panorama(far,seed=1,eye=(0,10,-45.),log=print):
    """→ (日圖, 夜圖, emin, emax)。每張 2048²：四列各 90 度，最下面 128 列是天頂漸層"""
    E=np.array(eye,float);emin,emax=-7.,20.
    if far:
        P=np.concatenate([g['pos'] for g in far]).astype(float)-E;el=np.degrees(np.arctan2(P[...,1],np.hypot(P[...,0],P[...,2])));emax=float(np.clip(el.max()+3,18,34))
    HH=HS*2;rgb=np.zeros((HH,4*W0,3),'f4');msk=np.zeros((HH,4*W0),'f4');e=np.radians(np.linspace(emax,emin,HH));dist=np.zeros((HH,4*W0),'f4')
    if far:
        s=Q(far);n=12;fov=2*np.degrees(np.arctan(np.tan(np.radians(max(emax,8)))/np.cos(np.radians(15))))+3;h=1500;fl=h/2/np.tan(np.radians(fov)/2);w=int(2*fl*np.tan(np.radians(16)))+2
        for i in range(n):
            a0=(i+.5)*2*np.pi/n;d=np.array([np.sin(a0),0,-np.cos(a0)]);al,nm,idb,zb=s.render(E,E+d,fov,w,h,ss=1,raw=True)
            nn=nm/np.maximum(np.linalg.norm(nm,axis=2,keepdims=True),1e-6);li=(.62+.5*np.abs(nn@np.array([.45,.6,.66])))[...,None];c=(al*li).astype('f4');m=(idb>=0).astype('f4');c*=m[...,None]
            x0,x1=int(round(i*4*W0/n)),int(round((i+1)*4*W0/n));da=(np.arange(x0,x1)+.5)/(4*W0)*2*np.pi-a0;mx=np.broadcast_to(w/2+fl*np.tan(da),(HH,x1-x0)).astype('f4');my=(h/2-fl*np.tan(e)[:,None]/np.cos(da)[None]).astype('f4');sm=lambda t,k:cv2.remap(t,mx,my,k,borderMode=cv2.BORDER_REPLICATE)
            rgb[:,x0:x1]=sm(c,cv2.INTER_LINEAR);msk[:,x0:x1]=sm(m,cv2.INTER_LINEAR);dist[:,x0:x1]=sm(np.where(idb>=0,zb,1500).astype('f4'),cv2.INTER_NEAREST)
    # 地平線以下沒有東西的地方：填地面色
    ed=np.degrees(e);t=np.clip(ed/28,0,1)[:,None,None]
    mean=(rgb[ed<2].reshape(-1,3).sum(0)/max(msk[ed<2].sum(),1)) if far else np.array([80,84,70.])
    base=np.where((ed<-.4)[:,None,None],mean,0)
    small=lambda im:cv2.resize(im,(4*W0,HS),interpolation=cv2.INTER_AREA)
    m=msk[...,None];hz=(1-np.exp(-(dist/1300)**1.3))[...,None]*.55
    # 白天：舊版用過、你說不錯的藍
    top,mid,hor=np.array([32,72,138.]),np.array([46,84,140.]),np.array([64,98,146.]);z=np.clip(ed/30,0,1)[:,None,None];sky=np.where(z<.4,hor+(mid-hor)*z/.4,mid+(top-mid)*(z-.4)/.6)
    cl=clouds(seed,4*W0,HH)[...,None]*(np.clip((ed-2.5)/4,0,1)*np.clip((emax-1.5-ed)/7,0,1))[:,None,None]*.75;sky=np.broadcast_to(sky,(HH,4*W0,3))*(1-cl)+np.array([118,132,152.])*cl
    bg=np.where((ed<-.4)[:,None,None],base*.42,sky);b=rgb*.42;b=b*(1-hz)+hor*m*hz;day=small((bg*(1-m)+b).astype('f4'))
    # 夜晚：暗樓＋亮窗
    ns=np.array([3,4,8.])+np.array([14,14,18.])*np.exp(-np.clip(ed,0,90)/9)[:,None,None];ns=np.broadcast_to(ns,(HH,4*W0,3));nb=np.where((ed<-.4)[:,None,None],mean*.05,ns)
    lum=rgb.mean(2);loc=cv2.blur(lum,(23,23));dk=(lum<loc-5)&(msk>.95)&(ed[:,None]>.15)&(np.abs(cv2.blur(lum*lum,(23,23))-loc*loc)>60);gn=(rgb[...,1]>rgb[...,0]+4);r=np.random.RandomState(7);cell=r.rand(HH//9+1,4*W0//7+1);cell=np.repeat(np.repeat(cell,9,0),7,1)[:HH,:4*W0];lit=(dk&~gn&(cell<.3)).astype('f4');lit=cv2.dilate(lit,np.ones((3,2),np.uint8));lit=cv2.GaussianBlur(lit,(3,3),0)[...,None]*(.5+.5*cell[...,None]/.3).clip(0,1);night=small((nb*(1-m)+rgb*[.055,.06,.085]*(1-lit)+lit*np.array([165,132,78.])*m).astype('f4'))
    out=[]
    for im,tp,ed_ in((day,top,day[2].mean(0)),(night,np.array([3,4,8.]),night[2].mean(0))):
        T=np.zeros((W0,W0,4),'f4');T[...,3]=255
        for i in range(4):T[i*HS:(i+1)*HS,:,:3]=im[:,i*W0:(i+1)*W0]
        k=np.linspace(0,1,128)[:,None,None];T[4*HS:,:,:3]=ed_*(1-k)+tp*k;T[-8:,:]=[0,0,0,255];out.append(T.clip(0,255).round().astype(np.uint8))
    log('   環景 遠景組',len(far),'三角',sum(len(g['pos']) for g in far),'仰角上限',round(emax,1),'城市佔地平線以上',round(float(msk[(ed>0)&(ed<8)].mean()),2));return out[0],out[1],emin,emax,eye
def dome(pan,night):
    d,n,emin,emax,eye=pan;C=np.array(eye,float);P=[];U=[];Nn=[];im=n if night else d;S=W0;el=[emin,-3,0,3,7,12,emax];sg=10
    pt=lambda a,e:np.array([RD*np.sin(a)*np.cos(np.radians(e)),RD*np.sin(np.radians(e)),-RD*np.cos(a)*np.cos(np.radians(e))])+C
    def quad(a0,a1,e0,e1,u0,u1,v0,v1):
        q=[pt(a0,e0),pt(a1,e0),pt(a1,e1),pt(a0,e1)];t=[(u0,v0),(u1,v0),(u1,v1),(u0,v1)]
        for i in((0,1,2),(0,2,3)):
            p=np.array([q[j] for j in i])
            if ar(p[None])[0]<1e-3:continue
            f=np.cross(p[1]-p[0],p[2]-p[0]);i=i if f@(C-p.mean(0))>0 else i[::-1];P.append([q[j] for j in i]);U.append([t[j] for j in i]);Nn.append([(0,0,1.) for j in i])
    for k in range(4):
        for i in range(sg):
            a0,a1=(k+i/sg)*np.pi/2,(k+(i+1)/sg)*np.pi/2;u0,u1=[np.clip((i+j)/sg,.6/S,1-.6/S) for j in(0,1)];V=lambda e:(k*HS+np.clip((emax-e)/(emax-emin)*HS,1.,HS-1.))/S
            for e0,e1 in zip(el,el[1:]):quad(a0,a1,e0,e1,u0,u1,V(e0),V(e1))
            hi=[emax,emax+(90-emax)*.25,emax+(90-emax)*.5,emax+(90-emax)*.75,89.9];vh=lambda e:(4*HS+1.5+(e-emax)/(90-emax)*112)/S
            for e0,e1 in zip(hi,hi[1:]):quad(a0,a1,e0,e1,u0,u1,vh(e0),vh(e1))
            for e0,e1 in((-89.9,-60),(-60,-30),(-30,-15),(-15,emin)):V0=(S-4)/S if e1<=-15 else (k*HS+HS-2)/S;quad(a0,a1,e0,e1,u0,u1,V0,V0)   # 往下包到正下方：任何縫隙看下去都不會是白底
    P=np.array(P,'f4');return dict(key='環景',names=['pano_sky'],pos=P,norm=np.array(Nn,'f4'),uv=np.array(U,float),img=im,src=im,alpha=False,gain=1.,glow=True,far=True,region='out',slot='p00')
# ── 本壘後上方後移：只移整層、不拉扯，露出的地方蓋屋頂 ──
C0=np.array([0,6.,-70.])
def plane(A,y):
    """在水平面 y 把跨越的三角形切開"""
    s=A[...,1]-y;k=(s.min(1)<-1e-3)&(s.max(1)>1e-3);o=[A[~k]]
    for t,d in zip(A[k],s[k]):
        U_,D_=[],[]
        for i in range(3):
            a,b=t[i],t[(i+1)%3];da,db=d[i],d[(i+1)%3];(U_ if da>=0 else D_).append(a)
            if da==0:D_.append(a)
            if da*db<0:q=a+(b-a)*(da/(da-db));U_.append(q);D_.append(q)
        for z in(U_,D_):
            for i in range(1,len(z)-1):o.append(np.array([[z[0],z[i],z[i+1]]]))
    return np.concatenate(o)
class Push:
    def __init__(s,occ,Qd,need,a0=15.,a1=62.):
        q=occ.reshape(-1,3).astype(float);best=None;q=q[(np.abs(q[:,0])<26)&(q[:,1]>7)&(q[:,2]>8)&(q[:,2]<75)];nd=need(q[:,1],q[:,2]) if len(q) else np.zeros(0);pc=lambda k:float(np.percentile(nd[k],99.5)) if k.any() else 1.
        z=(Qd[...,2].mean(1)>5)&(np.abs(Qd[...,0]).mean(1)<60) if len(Qd) else np.zeros(0,bool);lo,hi=(Qd[z][...,1].min(1),Qd[z][...,1].max(1)) if z.any() else (np.zeros(0),np.zeros(0))
        for y in np.arange(8,14.6,.25):   # 切在座位最少、留下的部分不擋鏡頭、後移最少的高度
            F=pc(q[:,1]>y+.05);c=np.minimum(hi-y,y-lo).clip(0).sum()+.1*abs(y-11)+8*(F-1)+40*float((q[:,2]<np.interp(q[:,1],[0,15.4,18,22,26],[10,18.9,23,28,34])+.3)[(q[:,1]<=y+.05)&(q[:,1]>7.5)].mean()>.004 if ((q[:,1]<=y+.05)&(q[:,1]>7.5)).any() else 0)
            if best is None or c<best[0]:best=(c,y,F)
        s.cost,s.y,s.F=best
        s.F=1.   # 停用：後推會讓本壘後方變形、還得補一圈水泥。看台一律維持 The Show 原形
        if s.F<1.03:s.F=1.
        s.a0,s.a1=a0,a1
    def w(s,p):
        az=np.degrees(np.arctan2(np.abs(p[...,0]),p[...,2]+70));t=np.clip((s.a1-az)/(s.a1-s.a0),0,1);return t*t*(3-2*t)*np.clip((p[...,2]+5)/12,0,1)*(p[...,2]<95)
    def mv(s,P):p=np.asarray(P,float);return C0+(p-C0)*(1+(s.F-1)*s.w(p))[...,None]
    def __call__(s,P,whole=False):
        """點（座位、燈泡）：高於分界才移；whole＝整片（末三維）用中心決定"""
        p=np.asarray(P,float);y=p[...,1].mean(-1,keepdims=True) if whole else p[...,1];return np.where((y>s.y)[...,None],s.mv(p),p)
    def apply(s,g,L=3.):
        if s.F==1:return
        A=pk(g);A=plane(A,s.y);u=A[...,1].mean(1)>s.y;lo,A=A[~u],A[u]
        def big(A):d=s.mv(A[...,:3])-A[...,:3];e=np.linalg.norm(A[:,[1,2,0],:3]-A[:,[0,1,2],:3],axis=2);return (e.max(1)>L)&(np.linalg.norm(d-d[:,[1,2,0]],axis=2).max(1)>.12)
        A=halve(A,big,7);A[...,:3]=s.mv(A[...,:3]);g.update({k:v for k,v in up(g,np.concatenate([lo,A])).items() if k in('pos','norm','uv')})
    def headroom(s,P):
        """蓋頂正下方、頭會穿出屋頂的座位不放觀眾"""
        if s.F==1 or getattr(s,'R',None) is None:return np.ones(len(P),bool)
        a=np.degrees(np.arctan2(P[:,0],P[:,2]+70));r=np.hypot(P[:,0],P[:,2]+70);return ~((np.abs(a)<s.a1)&(P[:,1]<=s.y)&(P[:,1]>s.y-1.45)&(r>np.interp(a,s.b,s.R)-.5))
    def cap(s,occ0,color):
        """occ0＝移動前的實體。分界面上，從原本前緣到新前緣補一片屋頂"""
        if s.F==1:return None
        p=occ0[(occ0[...,1].min(1)<s.y+4)&(occ0[...,1].max(1)>s.y)].astype(float);p=p.reshape(-1,3);p=p[(p[:,2]>0)&(p[:,1]>s.y-.2)&(p[:,1]<s.y+5)];a=np.degrees(np.arctan2(p[:,0],p[:,2]+70));r=np.hypot(p[:,0],p[:,2]+70);b=np.arange(-s.a1,s.a1+.1,2.);R=np.full(len(b),np.nan)
        for i,t in enumerate(b):
            k=np.abs(a-t)<1.6
            if k.sum()>3:R[i]=np.percentile(r[k],1.5)
        ok=~np.isnan(R)
        if ok.sum()<3:return None
        R=np.interp(b,b[ok],R[ok]);R=np.array([np.median(R[max(0,i-3):i+4]) for i in range(len(R))]);R=np.array([R[max(0,i-2):i+3].mean() for i in range(len(R))]);s.b,s.R=b,R;T=[]
        for i in range(len(b)-1):
            q=[]
            for j,(z,rr) in enumerate(((i,0),(i+1,0),(i+1,1),(i,1))):
                t=np.radians(b[z]);f=1+(s.F-1)*s.w(np.array([R[z]*np.sin(t),s.y,R[z]*np.cos(t)-70]));q.append((R[z]*(f if rr else 1)+(.5 if rr else -.3))*np.array([np.sin(t),0,np.cos(t)])+[0,s.y+.03,-70])
            n=max(1,int(np.linalg.norm(q[2]-q[1])//8)+1);l=lambda a,b,k:a+(b-a)*k/n
            for k in range(n):c=[l(q[0],q[3],k),l(q[1],q[2],k),l(q[1],q[2],k+1),l(q[0],q[3],k+1)];T+=[[c[0],c[1],c[2]],[c[0],c[2],c[3]]]
        W=[]   # 上層連同高度一起放大，蓋頂後緣到上層底部之間補一道立面
        for i in range(len(b)-1):
            q=[]
            for z,h in((i,0),(i+1,0),(i+1,1),(i,1)):
                v=np.radians(b[z]);u=np.array([np.sin(v),0,np.cos(v)]);g=np.array([R[z]*u[0],s.y,R[z]*u[2]-70]);m=s.mv(g);x=m if h else np.array([m[0],s.y,m[2]]);q.append(x+u*.35+[0,.12 if h else -.1,0])
            W+=[[q[0],q[1],q[2]],[q[0],q[2],q[3]]]
        T=np.array(T,'f4');n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);T[n[:,1]<0]=T[n[:,1]<0][:,::-1];D=T[:,::-1]-np.array([0,.25,0],'f4');W=np.array(W,'f4');g=flatgroup('屋頂蓋',np.concatenate([T,D,W]),color,np.r_[np.ones(len(T)),-np.ones(len(D)),np.zeros(len(W))]);e=slice(-len(W),None);c=W.mean(1,keepdims=True);nn=np.array([0,0,-70.])-c;nn[...,1]=0;g['norm'][e]=nn/np.linalg.norm(nn,axis=2,keepdims=True);a=np.arctan2(W[...,0],W[...,2]+70);g['uv'][e]=np.stack([(a-a.min(1,keepdims=True))*8,(W[...,1]-W[...,1].min(1,keepdims=True))/9.],2).clip(0,1);return g
def noise(color,S=256,seed=3,k=.10):
    r=np.random.RandomState(seed);n=sum(cv2.resize(r.randn(z,z).astype('f4'),(S,S),interpolation=cv2.INTER_CUBIC)*w for z,w in((8,.5),(32,.35),(128,.35)));im=np.array(color,'f4')*(1+k*n)[...,None];return np.dstack([im.clip(0,255),np.full((S,S),255)]).astype(np.uint8)
def flatgroup(key,T,color,up_=None):
    T=np.asarray(T,'f4');im=noise(color,k=.045);u=T[...,[0,2]]/9.;u=u-np.floor(u.min(1,keepdims=True));u=u/np.maximum(np.ceil(u.max(1,keepdims=True)-1e-6),1);n=np.zeros_like(T);n[...,1]=1 if up_ is None else up_[:,None];return dict(key=key,names=['cement'],pos=T,norm=n,uv=u.astype(float),img=im,src=im,alpha=False,gain=1.,glow=False,far=False,boost=0)
CEM=(112,112,110)   # 進遊戲會被放大約 1.3 倍（朝上面再乘 UP=.62、光照 2.1）→ 約 146 的水泥灰
FLOOR=92.   # 看台地板的目標亮度（再乘 UP=.62 ≈ 57，低於日職球場中位數 80，不會曝成白色）
MINA=4
def cement(gs,lim=95.,log=print):
    """朝上、偏亮的看台地面：用原模型貼圖，保留紋理與色調，只把亮度壓到不會曝白"""
    o=[];tot=0
    for g in gs:
        p=g['pos'];n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);a=np.linalg.norm(n,axis=1);c=p.mean(1);st=(np.ptp(p[...,1],axis=1)<1.)&(np.maximum(np.ptp(p[...,0],axis=1),np.ptp(p[...,2],axis=1))>.9);k=((np.abs(n[:,1])>.72*a)|st)&(np.hypot(c[:,0],c[:,2]+50)<185)&(c[:,1]>-2.6)   # st＝階梯立面
        if g['glow'] or g['alpha'] or not k.any():o.append(g);continue
        im=g['img'];h,w=im.shape[:2];s=cv2.blur(im[...,:3],(max(3,w//24),max(3,h//24))).astype(float);u=g['uv'].mean(1)%1;q=s[(u[:,1]*h).astype(int)%h,(u[:,0]*w).astype(int)%w];L=q.mean(1);sat=q.max(1)-q.min(1);k&=(sat<45)&(L>lim)
        if a[k].sum()/2<MINA:o.append(g);continue
        f=float(np.average(L[k],weights=a[k]+1e-6));x=im.astype('f4');uu=(u[k]*[w,h]).astype(int);sd=float(im[uu[:,1]%h,uu[:,0]%w,:3].mean(1).std());m_=s.astype('f4')*(FLOOR/f);dt=(x[...,:3]-s)*(FLOOR/f);r_=float(np.clip(9/max(dt.std(),1e-3),1.,2.2));x[...,:3]=m_+dt*r_
        if dt.std()*r_<4:x[...,:3]*=cv2.resize(grain(),(w,h),interpolation=cv2.INTER_LINEAR)[...,None]   # 原貼圖是素面 → 疊 The Show 水泥紋理
        x[...,:3]=np.minimum(x[...,:3],150);x=x.clip(0,255).astype(np.uint8);z=dict(sub(g,k),img=x,src=x,key=g['key']+'灰');tot+=a[k].sum()/2;o.append(z)
        if (~k).any():o.append(sub(g,~k))
    log('   原貼圖地板 面積',int(tot),'m²');return o
_GR=[]
def grain():
    """素面地板用的水泥紋理（平均 1）"""
    if not _GR:_GR.append(noise((100,100,100),256,7,.07)[...,0].astype('f4')/100.)
    return _GR[0]
def under(Qd,log=print):
    """每一區座位底下鋪一片水泥底板（往四周多鋪 1 公尺、低 0.3 公尺）"""
    T=[]
    for q in np.asarray(Qd,float):
        a,b,c,d=q   # 前排左右、後排左右
        w=(b-a+c-d)/2;l=(d-a+c-b)/2;lw,ll=np.linalg.norm(w),np.linalg.norm(l[[0,2]])
        if lw<.5 or ll<.5 or lw>60 or np.linalg.norm(l)>60:continue
        w=w/lw;l=l/ll;z=np.array([a-w*1.-l*.45,b+w*1.-l*.45,c+w*1.+l*.9,d-w*1.+l*.9])-[0,.32,0];m=max(1,int(np.linalg.norm(z[3]-z[0])//9)+1);f=max(1,int(lw//9)+1);G=lambda s,t:(z[0]*(1-s)+z[1]*s)*(1-t)+(z[3]*(1-s)+z[2]*s)*t
        for i in range(f):
            for j in range(m):
                v=[G(i/f,j/m),G((i+1)/f,j/m),G((i+1)/f,(j+1)/m),G(i/f,(j+1)/m)];T+=[[v[0],v[1],v[2]],[v[0],v[2],v[3]]]
    T=np.array(T,'f4');n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);T[n[:,1]<0]=T[n[:,1]<0][:,::-1];log('   底板 區',len(Qd),'三角',len(T));return flatgroup('水泥底板',T,CEM)
def apron(gs,grass,dirt,log=print,out=3.5,st=.25):
    """場地邊緣往外補一圈：靠場地是紅土色，避免和護欄之間漏白；休息區坑不蓋"""
    x0,z0,n=-140.,-170.,int(280/st);px=lambda t:np.round((t-[x0,z0])/st*16-8).astype(np.int32);F=np.zeros((n,n),np.uint8);D=np.zeros((n,n),np.uint8)
    for t in px(grass[...,[0,2]].astype(float)):cv2.fillConvexPoly(F,t,255,8,4)
    for t in px(dirt[...,[0,2]].astype(float)):cv2.fillConvexPoly(F,t,255,8,4);cv2.fillConvexPoly(D,t,255,8,4)
    F=cv2.morphologyEx(F,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8));f=F.copy();ff=np.zeros((n+2,n+2),np.uint8);cv2.floodFill(f,ff,(0,0),255);F|=~f&255   # 場內的洞補滿
    pit=np.zeros((n,n),np.uint8)
    for g in gs:
        p=g['pos'];c=p.mean(1);nn=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);k=(c[:,1]<-.16)&(c[:,1]>-6)&(np.abs(nn[:,1])>.5*np.linalg.norm(nn,axis=1))&(np.hypot(c[:,0],c[:,2]+50)<160)&(np.abs(p[...,1].max(1))<4)
        for t in px(p[k][...,[0,2]].astype(float)):cv2.fillConvexPoly(pit,t,255,8,4)
    pit0=pit.copy();big=cv2.connectedComponentsWithStats(pit);
    for i in range(1,big[0]):
        if big[2][i,4]*st*st>900:pit[big[1]==i]=0      # 整片地下層不算坑
    for d in pits(np.concatenate([g['pos'] for g in gs if not g['alpha']]).astype(float)).values():   # 和地下層連在一起的休息室（德州）也不能蓋
        cv2.fillConvexPoly(pit,px(np.array([[d['c']+d['u']*i*(d['half']+.6)+d['f']*j for i,j in((-1,d['back']-.5),(1,d['back']-.5),(1,d['front']),(-1,d['front']))]]))[0],255,8,4)
        w=np.zeros_like(pit);cv2.fillConvexPoly(w,px(np.array([[d['c']+d['u']*i*(d['half']+3)+d['f']*j for i,j in((-1,d['back']-1),(1,d['back']-1),(1,d['front']+3),(-1,d['front']+3))]]))[0],255,8,4);pit|=pit0&w   # 附近照實際地板挖空
    r=int(out/st);K=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,)*2);R=(cv2.dilate(F,K)>0)&~(cv2.erode(F,np.ones((3,3),np.uint8))>0)&~(cv2.dilate(pit,np.ones((3,3),np.uint8))>0);T=[]
    s=4;Rs=R.copy()   # 1 公尺大格先併，剩下用小格橫條
    for i in range(0,n-s,s):
        for j in range(0,n-s,s):
            if Rs[i:i+s,j:j+s].all():Rs[i:i+s,j:j+s]=0;T.append((j,i,j+s,i+s))
    for i in range(n):
        row=Rs[i];d=np.flatnonzero(np.diff(np.r_[0,row.astype(np.int8),0]))
        for a,b in zip(d[::2],d[1::2]):T.append((a,i,b,i+1))
    T=np.array(T,float)*st+[x0,z0,x0,z0];y=-.055;q=lambda a,b:np.stack([T[:,a],np.full(len(T),y),T[:,b]],1);A,B_,C,D_=q(0,1),q(0,3),q(2,3),q(2,1);T3=np.concatenate([np.stack([A,B_,C],1),np.stack([A,C,D_],1)]);log('   邊緣補地 三角',len(T3),'面積',int(R.sum()*st*st),'m²');return flatgroup('邊緣地',T3,(122,86,62))
# ── 球場座標表 ──
def table(g):
    e=g.find(b'h_bench_pawa\0');p=None
    for i in range(0,120):
        q=e-32*i
        if q<8:break
        n,=struct.unpack_from('<I',g,q-8)
        if i<n<140 and all(32<g[q+j*32]<127 for j in range(n)):p=q;break
    if p is None:return None
    N=[g[p+i*32:p+i*32+32].split(b'\0')[0].decode('latin1') for i in range(n)];q=p+32*n;end=g.find(b'CHUNKEND',q)
    for w in(1,2):
        for c in range((end-q)//36,0,-1):
            o=q+36*c
            if o+w*n>end+8:continue
            t=list(g[o:o+n]) if w==1 else list(struct.unpack_from('<%dH'%n,g,o))
            if sum(t)==c:return N,t,q,np.frombuffer(g,'<f4',9*c,q).reshape(c,9).astype(float).copy()
    return None
def pits(V):
    """休息區地板：{1:一壘側, -1:三壘側} → 中心、沿牆方向、朝場內方向、半長、前緣、後緣、地板高"""
    n=np.cross(V[:,1]-V[:,0],V[:,2]-V[:,0]);a=np.linalg.norm(n,axis=1)/2;c=V.mean(1);m0=(np.abs(n[:,1])>1.9*a)&(c[:,1]<-.3)&(c[:,1]>-2.4)&(np.abs(c[:,0])>12)&(np.abs(c[:,0])<48)&(c[:,2]>-32)&(c[:,2]<17);o={};st=.2;N=300
    for sg in(1,-1):
        k=m0&(c[:,0]*sg>0);im=np.zeros((N,N),np.uint8);H_=np.full((N,N),np.nan)
        for t,y in zip(V[k],c[k,1]):
            q=np.round((np.c_[np.abs(t[:,0]),t[:,2]+35])/st*16-8).astype(np.int32);z=np.zeros((N,N),np.uint8);cv2.fillConvexPoly(z,q,1,8,4);im|=z;H_[z>0]=np.fmin(np.where(np.isnan(H_[z>0]),y,H_[z>0]),y)
        im=cv2.morphologyEx(im,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8));er=cv2.morphologyEx(im,cv2.MORPH_OPEN,np.ones((6,6),np.uint8));L=cv2.connectedComponentsWithStats(er)
        best=None
        for i in range(1,L[0]):
            ys,xs=np.nonzero(L[1]==i);A=len(xs)*st*st;cx,cz=xs.mean()*st,ys.mean()*st-35
            if A<9:continue
            s_=min(A,60)-1.2*abs(cz+4)
            if best is None or s_>best[0]:best=(s_,xs*st+st/2,ys*st-35+st/2,ys,xs)
        if best is None:continue
        _,x,z,ys,xs=best;hv=H_[ys,xs];hb=np.round(hv,1);hm=max(set(hb[~np.isnan(hb)]),key=lambda v:(np.abs(hb-v)<.25).sum());kk=np.abs(hv-hm)<.45;x,z,ys,xs=x[kk],z[kk],ys[kk],xs[kk];p=np.c_[x,z];mu=p.mean(0);u=np.linalg.svd(p-mu,full_matrices=False)[2][0];u=u if u[1]<0 else -u;f=np.array([u[1],-u[0]]);f=f if f@(np.array([0,-22.])-mu)>0 else -f;s=(p-mu)@u;d=(p-mu)@f;a0,a1=np.percentile(s,[2,98])
        if a1-a0>27:
            w=np.arange(a0,a1-26,.5);a0=w[np.argmax([((s>=v)&(s<v+26)).sum()-3*abs((mu+u*(v+13))[1]+4) for v in w])];a1=a0+26
        kk=(s>=a0)&(s<=a1);d0,d1=np.percentile(d[kk],[6,94]);d0=max(d0,d1-4.5);mu=mu+u*(a0+a1)/2;h=float(np.nanmedian(H_[ys,xs]));o[sg]=dict(c=mu*[sg,1],u=u*[sg,1],f=f*[sg,1],half=(a1-a0)/2,front=d1,back=d0,y=h)
    return o
def anchor(D):
    """定位點：沿牆／前緣偏移由 休息室定位.py 掃出來（兩側都看得到人）"""
    import json;d=D[1];b=(1,1.6)
    try:
        for f in __import__('glob').glob(os.path.dirname(os.path.abspath(__file__))+'/輸出/定位_*.json'):
            j=json.load(open(f))
            if np.hypot(*(d['c']+d['u']*j['along']+d['f']*(d['front']+j['front'])-j['pos']))<.05:b=(j['along'],j['front'])
    except OSError:pass
    return d['c']+d['u']*b[0]+d['f']*(d['front']+b[1])
def nopit(P,V,log=print):
    """休息室坑裡、坑前 1.5 公尺內不坐觀眾 → 保留遮罩"""
    k=np.ones(len(P),bool)
    for sg,d in pits(V).items():x=P[:,[0,2]]-d['c'];a,f=x@d['u'],x@d['f'];k&=~((np.abs(a)<d['half']+1)&(f<d['front']+1.5)&(f>d['back']-.3)&(P[:,1]<1.4))
    log('   休息室坑裡移走觀眾',int((~k).sum()));return k
ANG=lambda v:np.degrees(np.arctan2(v[0],v[1]))
def coords(raw,V,LP,P,edge,log=print):
    """raw＝原廠 GDS（含 32 位元組表頭）；V＝整座球場三角形；LP＝燈板；P＝座位點；edge(方向角°)→護欄距離"""
    r=table(raw);D=pits(V);b=bytearray(raw)
    if r is None or len(D)<2:log('   座標表 找不到',r is None,len(D));return raw,D,None
    N,t,q,A=r;s=np.r_[0,np.cumsum(t)];sl={n:slice(s[i],s[i+1]) for i,n in enumerate(N)};old={}
    for sg,h in((1,'h'),(-1,'v')):
        n=[k for k in(f'{h}_bench_pawa',f'bench_{h}_sit',f'bench_{h}_stand') if k in sl];p=np.concatenate([A[sl[k]] for k in n]);p=p[p[:,1]>-100];xz=p[:,[0,2]]/10;mu=xz.mean(0);u=np.linalg.svd(xz-mu,full_matrices=False)[2][0];u=u if u[1]<0 else -u;f=np.array([u[1],-u[0]]);f=f if f@(np.array([0,-22.])-mu)>0 else -f;w=(xz-mu)@u;mu=mu+u*(w.max()+w.min())/2;old[sg]=dict(c=mu,u=u,f=f,half=np.ptp(w)/2,dep=np.ptp((xz-mu)@f),y=float(np.median(p[:,1]))/10)
    def to(p,sg,front=None):
        o,n=old[sg],D[sg];xz=p[:,[0,2]]/10-o['c'];a=xz@o['u'];d=xz@o['f'];k=min((n['half']-.8)/max(o['half'],1),1.25);mid=(n['front']+n['back'])/2;dp=max(n['front']-n['back']-.8,.2)
        e=np.clip(d*min(1,dp/max(o['dep'],.1)),-dp/2,dp/2)+mid if front is None else np.full(len(p),n['front']+front)
        x=n['c']+a[:,None]*k*n['u']+e[:,None]*n['f'];z=p.copy();z[:,0],z[:,2]=x[:,0]*10,x[:,1]*10;z[:,1]=0 if front is not None else np.where((p[:,1]<-50)&(p[:,1]>-200),0,p[:,1]-o['y']*10)+n['y']*10;z[:,4]=p[:,4]+ANG(n['f'])-ANG(o['f']);return z
    hide=lambda k:A.__setitem__((sl[k],1),-5000.);mv=[];gone=[];rest=[]
    rs=np.random.RandomState(5);S=P[rs.permutation(len(P))] if len(P) else P
    for n in N:
        k=sl[n];sg=1 if re.search('_h(_|$)|^h_|1st',n) else -1
        if not len(A[k]):continue
        if re.match('[hv]_bench|bench_[hv]_|rain_ignore',n):A[k]=to(A[k],sg);mv.append(n)
        elif n.startswith('benchexits'):A[k]=to(A[k],sg,.9);mv.append(n)
        elif re.match('[hv]_camera|cameraman',n):   # 護欄內側、休息區靠外野那端
            d=D[sg];m=t[N.index(n)]
            for i in range(m):
                x=d['c']+d['u']*(d['half']+(1.5+1.7*i if 'pawa' in n else 7.+1.3*i));rr=np.hypot(*x);R=edge(np.degrees(np.arctan2(x[0],-x[1])));x=x/rr*(min(rr,R)-1.3);A[k][i,[0,2]]=x*10;A[k][i,1]=0;A[k][i,4]=ANG(np.array([0,-6.])-x)
            mv.append(n)
        elif n=='flash' and len(S):m=t[N.index(n)];A[k][:,:3]=(S[:m]+[0,1.2,0])*10 if len(S)>=m else A[k][:,:3];mv.append(n)
        elif n in('light','lens'):
            m=t[N.index(n)]
            for i in range(m):
                if i<len(LP) and n=='light' or n=='lens' and i<min(len(LP),m):
                    c,rv,u_=LP[i];w,hh=np.linalg.norm(rv),np.linalg.norm(u_);f=np.array([0,-35.])-c[[0,2]];A[k][i,:3]=c*10;A[k][i,4]=ANG(f)
                    if n=='light':A[k][i,3]=-.1;A[k][i,5]=0;A[k][i,6:8]=[float(np.clip(w*2.2,8,34)),float(np.clip(hh*2.2,5,18))]
                else:A[k][i,1]=-5000.
            mv.append(n)
        elif re.match('cgirl|kisya|hata|flag|sb_flag|b[123]$|o[12]$|s[12]$|choshin|tanshin',n):hide(n);gone.append(n)
        else:rest.append(n)
    b[q:q+36*len(A)]=A.astype('<f4').tobytes()
    from gds import text
    T=text(bytes(b));m=[re.search(rb'BENCH_POS_'+k+rb' ([-0-9.]+)',T) for k in(b'X',b'Z')];z=np.zeros(9);z[[0,2]]=anchor(D)*10   # 休息室專用鏡頭的定位點：原廠都在休息室正前緣
    for g,v in zip(m,(z[0],z[2])):n=f'{v:.6f}'[:len(g[1])];T=T[:g.start(1)]+n.encode()+T[g.end(1):]
    j=T.find(b'\0');txt=max(x.end(1) for x in m);b[32:32+txt+4]=bytes(c^0x5f for c in T[:txt+4]);assert len(b)==len(raw)
    log('   座標表 搬',mv);log('   座標表 收起',gone,'不動',rest,'錨點',round(z[0]/10,1),round(z[2]/10,1))
    for sg in(1,-1):d=D[sg];log('   休息區',{1:'一壘',-1:'三壘'}[sg],'中心',d['c'].round(1).tolist(),'長',round(2*d['half'],1),'深',round(d['front']-d['back'],1),'地板',round(d['y'],2))
    return bytes(b),D,(N,t,A)

def edger(V):
    """(方向角°：0 中外野、±180 本壘後) → 護欄距離"""
    k=(V[...,1].min(1)<.6)&(V[...,1].max(1)>.6);T=V[k];o=[]
    for a in((0,1),(1,2),(2,0)):
        p,q=T[:,a[0]],T[:,a[1]];d=q[:,1]-p[:,1];g=(p[:,1]-.6)*(q[:,1]-.6)<=0;t=np.where(np.abs(d)>1e-6,(.6-p[:,1])/np.where(np.abs(d)>1e-6,d,1),0);x=p+(q-p)*t[:,None];x[~g]=np.nan;o.append(x)
    o=np.stack(o,1);lo=np.fmin(np.fmin(o[:,0],o[:,1]),o[:,2]);import warnings;S=[]
    for i,j in((0,1),(1,2),(2,0)):
        g=~np.isnan(o[:,i,0])&~np.isnan(o[:,j,0]);S+=[o[g,i]+(o[g,j]-o[g,i])*u for u in np.linspace(0,1,14)]
    S=np.concatenate(S)[:,[0,2]];r=np.hypot(*S.T);a=np.degrees(np.arctan2(S[:,0],-S[:,1]));m=r>12
    def f(az):
        k=m&(np.abs((a-az+180)%360-180)<1.2);return float(np.percentile(r[k],1)) if k.sum()>3 else 35.
    return f
