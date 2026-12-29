"""python 看台碰撞.py [驗|寫] 球場…  外野判定照 The Show 看台重建（輸出/C*.CHK）
原本牆後只有 8 公尺平地＋隱形牆，球過牆就掉到看台底下。這裡補：看台斜面（材質 22，和原廠甲子園同一種）、界外側牆線照模型、最外圈擋牆。
內野 40 格（iz>=6）一個位元組都不動。"""
import sys,os,struct;_a=sys.argv;sys.argv=['x'];H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H,H+'/../球場工具v2',H+'/../libs'];import numpy as np,optimize_all_atari as OA,rdblib,別名
from 休息室站位 import ray
from 守備鏡頭 import G
sys.argv=_a;ST=2.5
def solid(n):
    k='N' if n=='PFONE4' and not os.path.exists(f'{H}/輸出/D{n}.CHK') else 'D';g=G(open(f'{H}/輸出/{k}{n}.CHK','rb').read(),None);V=g.V[~g.cr[g.m]] if hasattr(g,'cr') else g.V;return V.astype(float)
class R:
    """平面格子索引，加速射線"""
    def __init__(s,V,c=6.):
        s.V=V;s.c=c;lo=np.floor(V[:,:,[0,2]].min(1)/c).astype(int);hi=np.floor(V[:,:,[0,2]].max(1)/c).astype(int);s.d={}
        ok=(hi-lo).max(1)<40
        for i in np.flatnonzero(ok):
            for a in range(lo[i,0],hi[i,0]+1):
                for b in range(lo[i,1],hi[i,1]+1):s.d.setdefault((a,b),[]).append(i)
        s.d={k:np.array(v) for k,v in s.d.items()}
    def near(s,p,q):
        n=max(2,int(np.hypot(*(np.array(q)-p))/s.c*2)+2);k={(int(np.floor(x/s.c))+i,int(np.floor(z/s.c))+j) for x,z in np.linspace(p,q,n) for i in(0,) for j in(0,)};L=[s.d[x] for x in k if x in s.d];return s.V[np.unique(np.concatenate(L))] if L else s.V[:0]
    def down(s,x,z,y):
        T=s.d.get((int(np.floor(x/s.c)),int(np.floor(z/s.c))));
        if T is None:return np.nan
        T=s.V[T];n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);T=T[np.abs(n[:,1])>.35*np.linalg.norm(n,axis=1)];d=ray(T,np.array([[x,y,z]]),np.array([0,-1.,0]),500.)[0] if len(T) else 500.;return y-d if d<500 else np.nan
    def out(s,p,d,far,hs):
        """由 p 往水平方向 d：各高度第一個面的距離"""
        q=p+d*far;T=s.near(p,q);D=np.array([d[0],0,d[1]]);return ray(T,np.array([[p[0],h,p[1]] for h in hs]),D,far) if len(T) else np.full(len(hs),far)
def walls(n,rs,zc):
    """牆線（左界外→外野→右界外），每點 (x,z遊戲座標,高)"""
    F=np.load(f'{H}/輸出/牆_{n}.npy');F=[(x,-z,h) for x,z,h in F];hs=np.arange(.35,6,.25);o={}
    for sg,e in((-1,F[0]),(1,F[-1])):
        u=np.array([sg,-1.])/2**.5;w=np.array([sg,1.])/2**.5;R0=np.hypot(e[0],e[1]);L=[]
        for r in np.arange(R0-.8,zc*2**.5-12,-1.5):
            p=u*r;d=rs.out(p,w,45.,hs);d0=min(d[0],d[1]);top=hs[0]
            for h,x in zip(hs,d):
                if x>d0+.9:break
                top=h
            L.append((r,d0 if d0<44 else np.nan,top))
        L=np.array(L);g=~np.isnan(L[:,1]);L[:,1]=np.interp(L[::-1,0][::-1] if 0 else -L[:,0],-L[g,0],L[g,1]) if g.any() else 5.
        md=np.array([np.median(L[max(0,i-2):i+3,1]) for i in range(len(L))]);L[:,1]=np.where(L[:,1]>md+2.5,md,L[:,1]);L[:,2]=np.maximum(L[:,2],.9);o[sg]=[tuple(np.r_[u*r+w*max(d,.15),h]) for r,d,h in L]
    return o[-1][::-1],F,o[1]
def build(n,rs=None,ex=()):
    raw=rdblib.RdiIndex().read_chk(別名.name(f'C{n}.CHK'))[1] if not os.path.exists(f'{H}/碰撞原廠/{n}.CHK') else open(f'{H}/碰撞原廠/{n}.CHK','rb').read()
    C,_,(nx,ny,nz)=OA.parse_atari_cells(raw);assert nz==10 and ny==1;gm=np.array(struct.unpack_from('<6f',raw,0x24));lo,hi=gm[:3],gm[3:];cs=(hi-lo)/[nx,ny,nz];zc=-(lo[2]+6*cs[2])/10;rs=rs or R(solid(n));o=[];seen=set()
    for ci,p,vo,nv,to,nt,*_ in C:   # 原廠外野格只留平地
        if ci//(nx*ny)>=6:continue
        for i in range(nt):
            q=struct.unpack_from('<4H',raw,to+32*i);v=[struct.unpack_from('<3f',raw,vo+16*j) for j in q[:3]];m=struct.unpack_from('<3f',raw,to+32*i+16);k=(tuple(np.round(v,1).ravel()),q[3])
            if max(a[1] for a in v)<4.5 and abs(m[1])>.8 and k not in seen:seen.add(k);o.append((*v,q[3],m))
    A,F,B=walls(n,rs,zc);al=[(x,z,h,'f') for x,z,h in A]+[(x,z,h,'w') for x,z,h in F]+[(x,z,h,'f') for x,z,h in B]
    wq=lambda a,b,y0,y1,m:OA._add_wall_quad(o,a[0],-a[1],b[0],-b[1],y0,y1,m)
    lim=lambda x,z:np.array([np.clip(x,lo[0]/10+1,hi[0]/10-1),np.clip(z,lo[2]/10+1,hi[2]/10-1)])
    prof=[]
    for i,(x,z,h,t) in enumerate(al):   # 往外的方向：牆線的法線
        a=np.array(al[max(0,i-2)][:2]);b=np.array(al[min(len(al)-1,i+2)][:2]);e=b-a;w=np.array([-e[1],e[0]])/max(np.hypot(*e),1e-6);w=w if w@(np.array([x,z])-[0,-45.])>0 else -w;r=[]
        for f in(.35,1.6,3.5,6.,9,12.5,17,22.,28.):
            q=np.array([x,z])+w*f;c=lim(*q)
            if np.hypot(*(c-q))>.05 and r:break
            y=np.nan
            for up in(1.2+f*.75,2.5+f*1.1):
                y=rs.down(c[0],c[1],h+up)
                if not np.isnan(y) and y>-3:break
            y=max(y,0) if not np.isnan(y) else (r[-1][2] if r else 0.);t=rs.down(c[0],c[1],95.);T=rs.d.get((int(np.floor(c[0]/rs.c)),int(np.floor(c[1]/rs.c))));u=99.
            if not np.isnan(t) and t>y+3 and T is not None:u=y+2+ray(rs.V[T],np.array([[c[0],y+2,c[1]]]),np.array([0,1.,0]),99.)[0]   # 上層底面
            r.append((*c,y,t if u<90 and t>y+3 else np.nan,min(u,t) if u<90 else np.nan))
        prof.append(r+[r[-1]]*(9-len(r)))   # 補滿同樣段數，最外圈擋牆才不會有縫
    for i in range(len(al)-1):
        a,b=al[i],al[i+1];h=max(a[2],b[2]);w=a[3]==b[3]=='w';m=(26,14,9) if w else (35,33,8);t=min(1.4,h);wq(a,b,-.3,t,m[0])
        if h>t+.05:wq(a,b,t,h,m[1])
        wq(a,b,h,300.,m[2]);p,q=prof[i],prof[i+1];K=min(len(p),len(q))
        P=[(a[0],a[1],min(a[2],p[0][2]+.0) if p[0][2]<a[2] else p[0][2])]+list(p[:K]);Q=[(b[0],b[1],min(b[2],q[0][2]) if q[0][2]<b[2] else q[0][2])]+list(q[:K])
        for j in range(K):
            for tr in((P[j][:3],Q[j][:3],Q[j+1][:3]),(P[j][:3],Q[j+1][:3],P[j+1][:3])):
                v=np.array([[c[0]*10,c[2]*10,c[1]*10] for c in tr]);nn=np.cross(v[1]-v[0],v[2]-v[0]);l=np.linalg.norm(nn)
                if l<1:continue
                if nn[1]<0:v=v[[0,2,1]];nn=-nn
                nn=nn/l;o.append((*[tuple(c) for c in v],22 if max(c[2] for c in tr)>.3 else 31,tuple(nn)))
        up=False
        for j in range(K):   # 上層看台：前緣立面＋頂面
            a_,b_=p[j],q[j];y1=np.array([a_[3],b_[3]]);y1=np.where(np.isnan(y1),y1[::-1],y1);y0=np.array([a_[4],b_[4]]);y0=np.where(np.isnan(y0),y0[::-1],y0)
            if np.isnan(y1).any():up=False;continue
            if not up or prev[0].max()+3<y1.min():wq(a_,b_,float(min(y0.min(),y1.max()-1)),float(y1.max()),22)
            if up:
                for tr in((prev[1]+(prev[0][0],),prev[2]+(prev[0][1],),b_[:2]+(y1[1],)),(prev[1]+(prev[0][0],),b_[:2]+(y1[1],),a_[:2]+(y1[0],))):
                    v=np.array([[c[0]*10,c[2]*10,c[1]*10] for c in tr]);nn=np.cross(v[1]-v[0],v[2]-v[0]);l=np.linalg.norm(nn)
                    if l<1:continue
                    if nn[1]<0:v=v[[0,2,1]];nn=-nn
                    o.append((*[tuple(c) for c in v],22,tuple(nn/l)))
            up=True;prev=(y1,tuple(a_[:2]),tuple(b_[:2]))
        wq(P[K],Q[K],-.5,300.,13)
    for (x,z,h) in(F[0],F[-1]):
        for s in range(6):
            g=lambda s:(x+.2*np.cos(np.pi*s/3),z+.2*np.sin(np.pi*s/3));wq(g(s),g(s+1),h,34.,18)
    for S,sg in((al[0],-1),(al[-1],1)):   # 和內野原廠牆的接縫：沿格線封起來
        z=-zc;X=[]
        for ci,p,vo,nv,to,nt,*_ in C:
            if ci//(nx*ny)!=6:continue
            for i in range(nt):
                q=struct.unpack_from('<4H',raw,to+32*i)
                if q[3] in(35,33):
                    v=np.array([struct.unpack_from('<3f',raw,vo+16*j) for j in q[:3]])/10
                    if v[:,2].min()<=z<=v[:,2].max() and (v[:,0]*sg>0).all():X.append(abs(v[np.abs(v[:,2]-z).argmin(),0]))
        L=[q for q in (A if sg<0 else B)];k=min(L,key=lambda q:abs(q[1]-z-.0));xo=abs(k[0])
        if X:
            xi=min(X)
            if abs(xi-xo)>.3:
                for y0,y1,m in((-.3,1.4,35),(1.4,3.,33),(3.,300.,8)):wq((sg*min(xi,xo),z-.15),(sg*max(xi,xo),z-.15),y0,y1,m)
    o+=list(ex)   # 補洞：球會穿過去的看得到的面
    cell=[[] for _ in range(nx*nz)];O=np.array([[a,b,c] for a,b,c,_,_ in o]);O=np.clip(O,lo+.5,hi-.5)
    for T,(_,_,_,m,nn) in zip(O,o):
        a=np.clip(np.floor((T.min(0)-.5-lo)/cs),0,[nx-1,0,nz-1]).astype(int);b=np.clip(np.floor((T.max(0)+.5-lo)/cs),0,[nx-1,0,nz-1]).astype(int)
        for iz in range(a[2],min(b[2],5)+1):
            for ix in range(a[0],b[0]+1):
                c0=lo[[0,2]]+cs[[0,2]]*[ix,iz]-.5;c1=c0+cs[[0,2]]+1   # 分離軸：斜長三角形不塞進碰不到的格
                P=T[:,[0,2]];ok=True
                for i in range(3):
                    e=P[(i+1)%3]-P[i];ax=np.array([-e[1],e[0]]);s=P@ax;cc=np.array([[c0[0],c0[1]],[c1[0],c0[1]],[c0[0],c1[1]],[c1[0],c1[1]]])@ax
                    if s.max()<cc.min() or s.min()>cc.max():ok=False
                if ok:cell[iz*nx+ix].append((T,m,nn))
    out=bytearray(raw[:0x40])
    for ci,p,vo,nv,to,nt,*_ in C:
        if ci//nx>=6:out+=raw[p:(to+nt*32+31)&~31];continue
        ix,iz=ci%nx,ci//nx;bm=lo+cs*[ix,0,iz];vm={};vl=[];tl=[]
        for T,m,nn in cell[ci]:
            id=[]
            for v in T:
                k=tuple(np.round(v,2))
                if k not in vm:vm[k]=len(vl);vl.append(v)
                id.append(vm[k])
            if len(set(id))==3:tl.append((*id,m,nn))
        out+=struct.pack('<6f2I',*bm,*(bm+cs),len(vl),0)+b''.join(struct.pack('<3fI',*v,0) for v in vl)+struct.pack('<4I',2,2,0,len(tl))+b''.join(struct.pack('<4H2I4f',*t[:4],0,0,*t[4],1.) for t in tl);out+=b'\0'*(-len(out)%32)
    out+=b'\xff'+b'\xcc'*15+b'CHUNKEND'+b'\0'*8;L=len(out);struct.pack_into('<I',out,0xC,L);struct.pack_into('<2I',out,0x18,L-0x20,L-0x3f);b=bytes(out)
    D,_,_=OA.parse_atari_cells(b);assert len(D)==len(C)
    for q,w in zip(C,D):
        if q[0]//nx>=6:e=q[4]+q[5]*32-q[1];assert raw[q[1]:q[1]+e]==b[w[1]:w[1]+e]
    return b,raw,zc,max(len(c) for c in cell)
def cells(b):
    C,_,g=OA.parse_atari_cells(b);o=[]
    for ci,p,vo,nv,to,nt,*_ in C:
        if nt:v=np.frombuffer(b,'<f4',nv*4,vo).reshape(-1,4)[:,:3]/10;t=np.frombuffer(b,np.uint8,nt*32,to).reshape(-1,32);i=t[:,:8].copy().view('<u2');k=~np.isin(i[:,3],(9,8));o.append(v[i[k,:3].astype(int)])
    return np.concatenate(o).astype(float)
def fly(T,az,v0,el,far=250):
    """拋物線 → 第一個碰到的點（分段射線）"""
    a,e=np.radians(az),np.radians(el);d=np.array([np.sin(a)*np.cos(e),np.sin(e),-np.cos(a)*np.cos(e)])*v0;p=np.array([0,1.,0]);dt=.08;A=T[:,0];lo,hi=T.min(1),T.max(1)
    for _ in range(100):
        q=p+d*dt+np.array([0,-4.9,0])*dt*dt;d=d*(1-.004)+np.array([0,-9.8,0])*dt;m=((lo<=np.maximum(p,q)+.01)&(hi>=np.minimum(p,q)-.01)).all(1)
        if m.any() and np.hypot(p[0],p[2])>45:
            s=q-p;l=np.linalg.norm(s);h=ray(T[m],p[None],s/l,99.)[0]
            if h<=l:return p+s/l*h
        p=q
        if p[1]<-.6:return p
    return p
def test(b,V,n):
    """100 多顆球：判定落點和看得到的第一個面差多少。漏＝球穿過看得到的面超過 1.5 公尺才停"""
    T=cells(b);k=np.hypot(V[...,0].mean(1),V[...,2].mean(1))<190;V=V[k&(V[...,2].min(1)<-15)];G0=np.array([[[-200,0,60],[200,0,60],[200,0,-200]],[[-200,0,60],[200,0,-200],[-200,0,-200]]],float);V=np.concatenate([V,G0]);bad=[];tot=0
    for az in np.arange(-56,57,7):
        for v0,el in((38,14),(42,18),(44,24),(43,32),(47,28),(41,40)):
            a=fly(V,az,v0,el);c=fly(T,az,v0,el);tot+=1;d=c-a;f=np.hypot(c[0],c[2])-np.hypot(a[0],a[2])
            if a[2]<-38 and (f>3 or c[1]<a[1]-3):bad.append((az,round(float(f),1),round(float(d[1]),1)))
    return len(bad),tot,bad[:5]
def path(az,v0,el):
    a,e=np.radians(az),np.radians(el);d=np.array([np.sin(a)*np.cos(e),np.sin(e),-np.cos(a)*np.cos(e)])*v0;p=np.array([0,1.,0]);dt=.08;o=[p]
    while p[1]>-.6 and len(o)<101:p=p+d*dt+np.array([0,-4.9,0])*dt*dt;d=d*(1-.004)+np.array([0,-9.8,0])*dt;o.append(p)
    return np.array(o)
def first(rs,P):
    """沿軌跡第一個碰到的點與那片三角形（用格子索引，快）"""
    for p,q in zip(P[:-1],P[1:]):
        if np.hypot(p[0],p[2])<=45:continue
        T=rs.near(p[[0,2]],q[[0,2]])
        if not len(T):continue
        s=q-p;l=np.linalg.norm(s);k=(T.min(1)<=np.maximum(p,q)+.01).all(1)&(T.max(1)>=np.minimum(p,q)-.01).all(1);T=T[k]
        if not len(T):continue
        A=T[:,0];e1=T[:,1]-A;e2=T[:,2]-A;d=s/l;h=np.cross(d,e2);t=(e1*h).sum(1);g=np.abs(t)>1e-9;t=np.where(g,t,1);c=p-A;u=(c*h).sum(1)/t;w=np.cross(c,e1);v=(w@d)/t;x=(e2*w).sum(1)/t;m=g&(u>=-1e-4)&(v>=-1e-4)&(u+v<=1.0001)&(x>1e-3)&(x<=l)
        if m.any():i=np.where(m,x,1e9).argmin();return p+d*x[i],T[i]
    return P[-1],None
G0=np.array([[[-200,0,60],[200,0,60],[200,0,-200]],[[-200,0,60],[200,0,-200],[-200,0,-200]]],float)
class R2(R):
    """大片地面不進格子，另外補"""
    def near(s,p,q):return np.concatenate([super().near(p,q),G0])
def thin(T):
    """細桿、欄杆柱、螢幕邊條：球擦過去打到後面的看台是正常的，不算漏，也不補（補了會變成空中的隱形牆）"""
    if T is None:return False
    a=np.linalg.norm(np.cross(T[1]-T[0],T[2]-T[0]))/2;h=np.ptp(T[:,[0,2]],axis=0).max();return h<.45 or a<.6
def leaks(rv,rt,az0):
    o=[];tot=0
    for az in np.arange(-56+az0,56.1,2):
        for v0,el in((38,14),(42,18),(44,24),(43,32),(47,28),(41,40)):
            P=path(az,v0,el);a,T=first(rv,P);c,_=first(rt,P);tot+=1;f=np.hypot(c[0],c[2])-np.hypot(a[0],a[2])
            if a[2]<-38 and (f>3 or c[1]<a[1]-3) and not thin(T):o.append((a,T,az,round(float(f),1)))
    return o,tot
def patch(L):
    """每個漏點：照那片看得到的面，補一塊 5 公尺見方的碰撞（面向打者）"""
    o=[]
    for a,T,az,f in L:
        if T is None:continue
        n=np.cross(T[1]-T[0],T[2]-T[0]);l=np.linalg.norm(n)
        if l<1e-6:continue
        n/=l;n=n if n@(a-[0,8,0])<0 else -n
        if abs(n[1])>.95:u=np.array([1.,0,0])
        else:u=np.cross([0,1.,0],n);u/=np.linalg.norm(u)
        w=np.cross(n,u);q=[a+u*i*2.5+w*j*2.5 for i,j in((-1,-1),(1,-1),(1,1),(-1,1))]
        for t in((0,1,2),(0,2,3)):
            v=np.array([q[i]*10 for i in t]);m=np.cross(v[1]-v[0],v[2]-v[0]);v=v if m@n>0 else v[[0,2,1]];o.append((*[tuple(x) for x in v],22,tuple(n)))
    return o
def closed(n,V):
    """建碰撞→找漏→補，最多 6 輪；最後用錯開 1 度的另一組球重驗"""
    rs=R(V);k=np.hypot(V[...,0].mean(1),V[...,2].mean(1))<190;rv=R2(V[k&(V[...,2].min(1)<-15)]);ex=[];h=[];b=build(n,rs)[0]
    z=0
    for i in range(24):
        L,t=leaks(rv,R2(cells(b)),(0,1,.5,1.5,.25,1.25,.75,1.75)[i%8]);h.append(len(L));z=0 if L else z+1
        if z==8:break
        if not L:continue
        L.sort(key=lambda x:-x[3]);nb=None
        while L:   # 超過大小上限就先補漏得最遠的一半
            nb=build(n,rs,ex+patch(L))[0]
            if len(nb)<=330000:break
            L=L[:len(L)//2];nb=None
        if nb is None:h.append('到大小上限');break
        ex+=patch(L);b=nb
    raw=build(n,rs,ex);L,t=leaks(rv,R2(cells(raw[0])),.125);return raw,h,len(L),t,[(x[2],x[3]) for x in L[:4]]
if __name__=='__main__':
    for n in sys.argv[2:]:
        V=solid(n);(b,raw,zc,mx),h,l,t,w=closed(n,V);print(n,'大小',len(b),'原廠',len(raw),'最多一格',mx,'｜每輪漏球',h,'重驗',l,'/',t,w,flush=True)
        if sys.argv[1]=='寫':open(f'{H}/輸出/C{n}.CHK','wb').write(b)
