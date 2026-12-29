"""python 清場調光.py [D|N] CODE…  從 輸出_1224i 讀、寫到 輸出：
1 清掉底檔球場的殘留（舊白線、舊凹凸圖、舊反光圖、釘鞋痕、畫進地面的黑影與舊筆觸）
2 地面與天空亮度配合新的曝光（搭配 光線.py 改的 SCN 檔）；環景換成舊版城市景（城市景.py）"""
import sys,os,re,struct,time,numpy as np,cv2;H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H,H+'/../球場工具v2',H+'/../libs',H+'/../球場預覽']
_a=sys.argv;sys.argv=['x'];from 裝球場 import ST;import 造球場 as M,注入 as J,環境 as E;sys.argv=_a
import txlib,texture2ddecoder as td;U=J.U;SRC,OUT=H+'/輸出_重建/',H+'/輸出_清場/'
GD,GN,SKY=1.18,.80,1.5
def bosmow(x,z):
    a=lambda ang,w:np.tanh(6*np.sin(np.pi*(x*np.cos(ang)+z*np.sin(ang))/w));r=np.hypot(x,z+19);o=1+.055*a(np.radians(45),7.)+.055*a(np.radians(-45),7.);i=1+.06*a(np.radians(45),4.2);k=np.clip((r-29)/2,0,1);return o*k+i*(1-k)
def vb(B,e):
    k=e['slot_idx'];o=e['v_off']-e['gpu_off'];b=bytearray(B.gpu[k]);return k,o,b,np.frombuffer(b,np.uint8,e['v_cnt']*e['stride'],o).reshape(-1,e['stride']).copy()
def tris(B,e):
    k=e['slot_idx'];x=np.frombuffer(B.gpu[k],'<u2',e['i_cnt'],e['i_off']-e['gpu_off']).astype(int);t=np.stack([x[:-2],x[1:-1],x[2:]],1);return t[(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2])]
def lines(B,c):
    """依連通塊刪掉底檔的準備區圓圈、舊外野弧線、舊本壘圓弧"""
    n=0
    for m in B.mats('_p01_'):
        e=m['mesh'];nm=e['name'].split('__')[-1]
        if re.search('spike|tsuchi|otoshi',nm):M.hide(B,m);n+=1;continue
        if 'line' not in nm or e['stride']==68:continue
        k,o,b,v=vb(B,e);p=v[:,:12].copy().view('<f4')
        if p[:,1].max()<-50:continue
        q=np.unique(p.round(3),axis=0,return_inverse=True)[1].ravel();par=np.arange(q.max()+1)
        def f(i):
            while par[i]!=i:par[i]=par[par[i]];i=par[i]
            return i
        for t in q[tris(B,e)]:
            a=f(t[0])
            for j in t[1:]:par[f(j)]=a
        r=np.array([f(i) for i in q]);hit=0
        for u in np.unique(r):
            w=r==u;lo,hi=p[w].min(0),p[w].max(0);s=hi-lo;ce=(lo+hi)/2
            ring=ce[2]>2.6 and abs(ce[0])>6                                   # 準備區圓圈（本壘後方兩側）
            arc=s[0]>25 and abs(ce[0])<3 and hi[2]<-20                        # 舊外野紅土弧
            back=lo[2]>1. and s[0]>8                                           # 舊本壘後圓弧
            diag=c=='BOS' and lo[2]>-3 and hi[2]>3.5 and s[0]>8               # 神戶通往休息區的斜線
            if ring or arc or back or diag:p[w]=[p[w][0,0],-500,p[w][0,2]];hit+=1
        if hit:
            v[:,:12]=p.view(np.uint8).reshape(-1,12);b[o:o+v.size]=v.tobytes();B.gpu[k]=bytes(b);n+=hit
    return n
def flat5(B,i,r,g):
    t=B.tdict(i);assert t['fmt']==71;B.gpu[t['slot']]=(bytes([r,r,0,0,0,0,0,0,g,g,0,0,0,0,0,0])*(t['blob']//16+1))[:len(B.gpu[t['slot']])]
def bc5(B,i):
    t=B.tdict(i);l=txlib.unswizzle(B.gpu[t['slot']][:t['blob']],t['w']//4*16,t['h']//4,1<<t['bh']).tobytes();return np.frombuffer(td.decode_bc5(l,t['w'],t['h']),np.uint8).reshape(t['h'],t['w'],4)[...,[2,1]].astype(float)
def nrm(B,g):
    n=0;done=set()
    for m in g:
        i,j=struct.unpack_from('<2H',B.hdr,m['off']+14)
        if i not in done and B.T[i]['fmt']==71:done.add(i);flat5(B,i,128,128);n+=1
        if j not in done and B.T[j]['fmt']==71:
            done.add(j);a=bc5(B,j)
            if cv2.resize(a.astype('f4'),(16,16),interpolation=cv2.INTER_AREA).reshape(-1,2).std(0).max()>2.5:flat5(B,j,*a.reshape(-1,2).mean(0).round().astype(int).tolist());n+=1
    return n
def pool(c,x,z):
    """夜間場地：每支燈柱照出來的亮度分布（內野平均＝1）"""
    p=SRC+f'燈_{ST[c][0]}.npy'
    if not os.path.exists(p):return 1.
    LP=np.load(p)
    if not len(LP):return 1.
    s=x[::8,::8],z[::8,::8];f=0
    for q,r,u in LP:
        w=np.clip(np.linalg.norm(r)*np.linalg.norm(u),2,40);d2=(s[0]-q[0])**2+(s[1]-q[2])**2+q[1]**2;aim=np.array([0,0,-38.])-q;aim/=np.linalg.norm(aim);D=np.stack([s[0]-q[0],0*s[0]-q[1],s[1]-q[2]],-1)/np.sqrt(d2)[...,None];f=f+w*q[1]/np.sqrt(d2)/d2*np.clip(D@aim,.15,1)**3
    k=np.hypot(s[0],s[1]+38)<50;f=np.clip(.45+.55*f/f[k].mean(),.62,1.35).astype('f4');return cv2.resize(f,x.shape[::-1],interpolation=cv2.INTER_CUBIC)[...,None]
def blackplate(B,i):
    """看台底下的底板 → 全黑（遊戲把內野看台收起來時看到的就是它）。色彩圖找一塊沒用到的角落塗黑，底板全部指過去"""
    lym=lambda m:struct.unpack_from('<H',B.hdr,m['off']+18)[0];g=[m for m in B.mats('p01_ground') if m['mesh']['stride']==68 and lym(m)==i];W=B.tdict(i)['w'];M_=np.zeros((W,W),np.uint8);P=[]
    for m in g:
        e=m['mesh'];_,_,_,v=vb(B,e);p=v[:,:12].copy().view('<f4');u=v[:,32:36].copy().view('<f2').astype(float);t=tris(B,e);lo=p[:,1]<-2.5
        if (lo&(p[:,1]>-50)).any():P.append(m)
        T=u[t[~lo[t].any(1)]];T=T-np.floor(T.mean(1,keepdims=True))
        for a in(-1,0,1):
            for b in(-1,0,1):
                for q in ((T+[a,b])*W*16-8).round().astype(np.int32):cv2.fillConvexPoly(M_,q,255,8,4)
    if not P:return 0
    n=24;s=cv2.boxFilter((M_>0).astype('f4'),-1,(n,n),normalize=False,anchor=(0,0),borderType=cv2.BORDER_CONSTANT)[:W-n,:W-n];y,x=np.unravel_index(s[::4,::4].argmin(),s[::4,::4].shape);y,x=y*4,x*4;assert s[y,x]<1,'色彩圖沒有空角落';im=B.img(i).copy();im[y:y+n,x:x+n]=[0,0,0,255];B.setimg(i,im);U_=np.array([(x+n/2)/W,(y+n/2)/W],'<f2')
    for m in P:
        e=m['mesh'];k,o,b,v=vb(B,e);p=v[:,:12].copy().view('<f4').copy();w=(p[:,1]<-2.5)&(p[:,1]>-50);v[w,32:36]=np.frombuffer(U_.tobytes(),np.uint8);q=v[:,40:44].copy();v[w,40:44]=np.frombuffer(U_.tobytes(),np.uint8)
        z=p[w,2];p[w,0]*=np.where(z>-31,1.75,1.);p[w,2]=np.where(z>0,z*3.6,z);v[:,:12]=p.view(np.uint8).reshape(-1,12);b[o:o+v.size]=v.tobytes();B.gpu[k]=bytes(b);r=p[p[:,1]>-50];struct.pack_into('<6f',B.hdr,e['chunk_pos']+0x24,*map(float,r.min(0)-.05),*map(float,r.max(0)+.05))
    return len(P)
CUR=['']
def macro(B,mt,ms,ng,mow):
    lym=lambda m:struct.unpack_from('<H',B.hdr,m['off']+18)[0]
    if lym(ms)!=lym(mt):macro1(B,mt,ms,ng,mow,(lym(mt),))   # 大都會、金鶯：草與土各一張色彩圖，兩張都畫
    return macro1(B,mt,mt if lym(ms)==lym(mt) else ms,ng,mow,(lym(mt),lym(ms)))
def macro1(B,mt,mu,ng,mow,used):
    e=mu['mesh'];_,_,_,v=vb(B,e);p=v[:,:12].copy().view('<f4').astype(float);u=v[:,32:36].copy().view('<f2').astype(float);k=((u>.02)&(u<.98)).all(1);A=np.linalg.lstsq(np.c_[p[:,0],p[:,2],np.ones(len(p))][k],u[k],rcond=None)[0]
    assert np.abs((np.c_[p[:,0],p[:,2],np.ones(len(p))]@A-u)[k]).max()<.004,'色彩圖座標不是平面投影'
    i=struct.unpack_from('<H',B.hdr,mu['off']+18)[0];assert '_lym' in B.T[i]['name'];W=B.tdict(i)['w'];e=mt['mesh'];_,_,_,v=vb(B,e);p=v[:,:12].copy().view('<f4').astype(float)
    T=p[tris(B,e)][...,[0,2]];uv=T@A[:2]+A[2];G=np.zeros((W,W),np.uint8)
    for du in(-1,0,1):
        for dv in(-1,0,1):
            for t in ((uv+[du,dv])*W*16-8).round().astype(np.int32):
                if t.max()>0 and t.min()<W*16:cv2.fillConvexPoly(G,t,255,cv2.LINE_AA,4)
    G=cv2.dilate(G,np.ones((3,3),np.uint8));FILL=G
    a=(np.arange(W)+.5)/W;U_,V_=np.meshgrid(a,a);c=u.mean(0);U_=U_+np.round(c[0]-U_);V_=V_+np.round(c[1]-V_)
    if u.min()>=-.01 and u.max()<=1.01:U_,V_=np.meshgrid(a,a)
    xz=np.linalg.solve(A[:2].T,np.stack([U_.ravel()-A[2,0],V_.ravel()-A[2,1]])).T.reshape(W,W,2);x,z=xz[...,0],xz[...,1]
    k_,lb,st,_=cv2.connectedComponentsWithStats((FILL<128).astype(np.uint8),connectivity=4);mm=np.linalg.norm(A[0]*W);rh=np.hypot(x,z);pz=z<-4   # 草皮裡和教練格對不上的小塊紅土 → 補草
    for q in range(1,k_):
        if st[q,4]/mm**2<14:
            w=lb==q
            if 15<rh[w].mean()<45 and st[q,4]/mm**2>.3:FILL[w]=255
    FILL=cv2.dilate(FILL,np.ones((3,3),np.uint8)) if 0 else FILL;G=cv2.GaussianBlur(FILL,(5,5),0)[...,None]/255.
    N=J.光影_noise;kg,kd=(U.KOSHIEN_MACRO_RGB_NIGHT*GN,U.HIROSHIMA_MACRO_RGB_NIGHT*GN) if ng else (U.KOSHIEN_MACRO_RGB*GD,U.HIROSHIMA_MACRO_RGB*GD)
    gr=((1+N(W,.035,1.2,3)+N(W,.02,.2,4))*mow(x,z))[...,None]*kg;d=1+N(W,.045,1.1,8)+N(W,.025,.2,9)
    for cx,cz,r,k in((0,.6,1.9,.09),(0,-18.4,1.5,.06),(19.4,-19.4,1.7,.08),(-19.4,-19.4,1.7,.08),(0,-38.8,1.7,.08),(26,-27,3.2,.05),(-26,-27,3.2,.05),(11,-43,3.2,.05),(-11,-43,3.2,.05)):d=d-k*np.exp(-((x-cx)**2+(z-cz)**2)/r**2)
    L_=pool(CUR[0],x,z) if ng else 1.
    B.setimg(i,np.dstack([((gr*G+d[...,None]*kd*(1-G))*L_).clip(0,255),np.full((W,W),255.)]).astype(np.uint8));o=[]
    for m in B.mats('_p01_'):   # 芬威的本壘圈、投手丘另有自己的小張色彩圖：改成同色紅土
        if m['mesh']['stride']!=68:continue
        j=struct.unpack_from('<H',B.hdr,m['off']+18)[0]
        if j not in used and j in B.T and '_lym' in B.T[j]['name'] and j not in o:w=B.tdict(j)['w'];o.append(j);B.setimg(j,np.dstack([((1+N(w,.03,1.1,8))[...,None]*kd).clip(0,255),np.full((w,w),255.)]).astype(np.uint8))
    return 1+len(o)
def domeof(B):
    for m in B.M['mats']:
        e=m['mesh']
        if e and '_p01_' not in e['name'] and e['stride']>=16:
            _,_,_,v=vb(B,e);p=v[:,:12].copy().view('<f4').astype(float)
            if np.ptp(p[:,0])>2*E.RD*.95 and np.ptp(p[:,2])>2*E.RD*.95 and p[:,1].max()>E.RD*.9:return m,p,v
    return None,None,None
def sky(B,c,ng):
    """環景換成該城市的舊版城市景（城市景.py）；樓太高的球場把環景上緣拉高"""
    import 城市景 as K
    m,p,v=domeof(B);assert m,(c,'找不到環景');i=B.ids(m)[0];im=B.img(i).copy();assert im.shape[0]==2048,im.shape
    if c in K.P:
        C=np.array([0,10,-45.]);q=p-C;R=np.linalg.norm(q,axis=1);el=np.degrees(np.arcsin(q[:,1]/R));sd=v.shape[1];uv=None
        for o_ in range(12,sd-3,4):
            t=v[:,o_:o_+4].copy().view('<f2').astype(float)
            if np.isfinite(t).all() and t.min()>=0 and .9<t[:,1].max()<=1.01 and np.ptp(t[:,0])>.9:uv=t;break
        k=(uv[:,1]*2048<4*E.HS)&(el>-20)&(el<60);r=(uv[k,1]*2048)%E.HS;w=(r>30)&(r<450);f=np.polyfit(r[w],el[k][w],1);emax,emin=f[1],f[1]+f[0]*E.HS;res=np.abs(np.polyval(f,r[w])-el[k][w]).max();assert res<.2,(c,res)
        a=np.degrees(np.arctan2(q[k,0],-q[k,2]))%360;row=np.floor((uv[k,1]*2048)/E.HS);pr=((row+uv[k,0])*90-a+180)%360-180;pr=np.abs(pr[w]);assert np.median(pr)<1,(c,'方位',np.median(pr))   # 圖列＝方位
        L=K.load(c,ng);s_,e2=K.plan(L[2])
        if abs(e2-emax)>.1:
            z=np.where(el<=emax+.01,emin+(el-emin)*(e2-emin)/(emax-emin),e2+(el-emax)*(90-e2)/(90-emax));z=np.where(el<emin,el,z);h=np.hypot(q[:,0],q[:,2]);u=q[:,[0,2]]/np.maximum(h,1e-9)[:,None];n=np.c_[u[:,0]*np.cos(np.radians(z)),np.sin(np.radians(z)),u[:,1]*np.cos(np.radians(z))]*R[:,None]+C
            e=m['mesh'];k_,o,b,_=vb(B,e);v[:,:12]=n.astype('<f4').view(np.uint8).reshape(-1,12);b[o:o+v.size]=v.tobytes();B.gpu[k_]=bytes(b)
        im=K.paint(im,L,s_,emin,e2,ng,E.W0,E.HS,E.clouds);print('   城市景',c,'仰角',round(emin,1),round(e2,1),'原',round(emax,1),'比例',s_)
    if not ng:f=im[...,:3].astype(float)*SKY;im[...,:3]=np.where(f>215,215+40*(1-np.exp(-(f-215)/40)),f).clip(0,255)
    B.setimg(i,im)
def go(d,c):
    CUR[0]=c;n=d+ST[c][0];r=open(SRC+n+'.CHK','rb').read();B=J.Body(r);ng=d=='N';g=[m for m in B.mats('p01_ground') if m['mesh']['stride']==68];pk=lambda k:[m for m in g if m['mesh']['name'].endswith(k+'.geo') or re.search(r'__'+k+r'(_pawa)?\.geo',m['mesh']['name'])][0]
    tn,sn=('02_turf','00_soil') if c=='BOS' else M.P[c][6:8];mt,ms=pk(tn),pk(sn);l=lines(B,c);k=nrm(B,g);q=macro(B,mt,ms,ng,bosmow if c=='BOS' else M.mower(c));sky(B,c,ng);bk=sum(blackplate(B,i) for i in {struct.unpack_from('<H',B.hdr,m['off']+18)[0] for m in(mt,ms)});b=B.done();assert len(b)==len(r);open(OUT+n+'.CHK','wb').write(b);print(c,n,'舊線塊',l,'攤平圖',k,'重畫色彩圖',q,'黑底板',bk,flush=True)
if __name__=='__main__':
    for d in sys.argv[1]:
        for c in sys.argv[2:]:go(d,c)
