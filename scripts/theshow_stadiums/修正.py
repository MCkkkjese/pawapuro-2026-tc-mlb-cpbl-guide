"""The Show 球場共用修正：夜空天幕、燈塔發光、招牌放大、本壘後方上層後移（鏡頭淨空）"""
import sys,os,re,struct,numpy as np,cv2
H=os.path.dirname(os.path.abspath(__file__))
def hd(im,k=4):
    """平面色塊標誌放大：先高品質放大，再把模糊的過渡帶收窄（重新描邊）；太細的小字只放大不收窄"""
    a=im.astype('f4');h,w=a.shape[:2];x=cv2.resize(a,(w*k,h*k),interpolation=cv2.INTER_CUBIC);x=cv2.GaussianBlur(x,(0,0),k*.3);base=x.copy()
    for r in(k*.75,k*.5):
        n=int(round(r))*2+1;e=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n));hi=cv2.dilate(x,e);lo=cv2.erode(x,e);d=hi-lo;t=np.clip((x-(hi+lo)/2)/np.maximum(d,1e-3)*2,-1,1);y=(hi+lo)/2+np.sign(t)*np.abs(t)**.5*d/2;m=np.clip((d-16)/30,0,1);x=x*(1-m)+y*m
    g=a[...,:3]@np.array([.3,.59,.11],'f4');f=np.abs(g-cv2.medianBlur(g.clip(0,255).astype(np.uint8),3).astype('f4'));c=np.abs(g-cv2.blur(g,(5,5)))   # 中值濾波會抹掉的＝一兩像素寬的筆畫
    q=cv2.blur(f,(7,7))/np.maximum(cv2.blur(c,(7,7)),3);q=cv2.resize(np.clip((q-.22)/.25,0,1),(w*k,h*k),interpolation=cv2.INTER_LINEAR)[...,None];x=x*(1-q)+base*q
    return cv2.GaussianBlur(x,(0,0),.6).clip(0,255).round().astype(np.uint8)
def sky(R=640.,seg=48):
    """夜空：近黑的半球，地平線一點點城市光"""
    el=np.radians([-12,-4,0,3,7,13,22,35,52,70,90]);E=np.degrees(el);az=np.linspace(0,2*np.pi,seg+1);v=(90-E)/102;P=[];U=[]
    q=lambda i,j:(R*np.cos(el[j])*np.sin(az[i]),R*np.sin(el[j]),R*np.cos(el[j])*np.cos(az[i]))
    for i in range(seg):
        for j in range(len(el)-1):
            a,b,c,d=q(i,j),q(i+1,j),q(i+1,j+1),q(i,j+1);ua,ub=(.02,.98) if i%2==0 else (.98,.02);w=[(ua,v[j]),(ub,v[j]),(ub,v[j+1]),(ua,v[j+1])];P+=[(a,b,c)]+([(a,c,d)] if j<len(el)-2 else []);U+=[w[:3]]+([(w[0],w[2],w[3])] if j<len(el)-2 else [])
    S=512;e=90-np.linspace(0,1,S)*102;t=np.exp(-np.clip(e,0,90)/11.)[:,None];col=np.array([3,4,8.])*(1-t)+np.array([15,16,22.])*t;im=np.repeat(col[:,None],S,1)+np.random.RandomState(2).uniform(-.5,.5,(S,S,1));im=np.dstack([im.clip(0,255).round(),np.full((S,S),255)]).astype(np.uint8)
    P=np.array(P,'f4');return dict(key='夜空',names=['night_sky'],pos=P,norm=np.broadcast_to(np.array([0,-1,0],'f4'),P.shape).copy(),uv=np.clip(np.array(U,float),0,1),img=im,src=im,alpha=False,gain=1.,glow=True,far=True,region='out',slot='p00')
C0=np.array([0,6.,-70.])
def need(y,z):
    """(y,z) 處的構造物要從外野鏡頭看出去等比例放大幾倍，才會退到『本壘上空』鏡頭路徑後面"""
    cy=np.array([0,15.4,18,22,26,30,35,40,80]);cz=np.array([10,18.9,23,28,34,40,47,54,110.])+3.;f=np.ones(len(y))
    for F in np.arange(1,2.0,.02):
        Y,Z=6+(y-6)*F,-70+(z+70)*F;bad=Z<np.interp(Y,cy,cz);f=np.where(bad,F+.02,f)
    return f
def pusher(occ,ylo=11.,yhi=12.4,a0=15.,a1=58.):
    """以中外野方向為中心把本壘後上方往外推；從場內看出去外觀不變。回傳 f(P)->P"""
    q=occ.reshape(-1,3).astype(float);az=np.degrees(np.arctan2(np.abs(q[:,0]),q[:,2]+70));k=(np.abs(q[:,0])<26)&(q[:,1]>yhi)&(q[:,2]>8)&(q[:,2]<75);F=float(np.percentile(need(q[k,1],q[k,2]),99.5)) if k.any() else 1.
    s=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1))
    def f(P):
        S=P.shape;p=np.asarray(P,float).reshape(-1,3);az=np.degrees(np.arctan2(np.abs(p[:,0]),p[:,2]+70));w=s((a1-az)/(a1-a0))*s((p[:,1]-ylo)/(yhi-ylo))*(p[:,2]>5)*(p[:,2]<90);return (C0+(p-C0)*(1+(F-1)*w)[:,None]).reshape(S)
    return f,F
def panels(P,gap=4.):
    """燈泡面三角形 → 每塊燈板 (中心,半寬向量,半高向量)"""
    c=P.mean(1);lab=np.full(len(P),-1);n=0
    for i in range(len(P)):
        if lab[i]>=0:continue
        st=[i];lab[i]=n
        while st:
            j=st.pop();lo,hi=P[j].min(0)-gap,P[j].max(0)+gap;m=np.flatnonzero((lab<0)&(P.min(1)<=hi).all(1)&(P.max(1)>=lo).all(1));lab[m]=n;st+=m.tolist()
        n+=1
    o=[]
    for k in range(n):
        q=P[lab==k].reshape(-1,3).astype(float)
        if np.ptp(q[:,1])<.8:continue
        m=q[:,[0,2]].mean(0);d=np.linalg.svd(q[:,[0,2]]-m,full_matrices=False)[2][0];t=(q[:,[0,2]]-m)@d;m=m+d*(t.max()+t.min())/2;h=np.ptp(t)/2;y0,y1=q[:,1].min(),q[:,1].max();N=np.array([d[1],-d[0]]);N=N if N@(np.array([0,-35.])-m)>0 else -N
        o.append((np.array([m[0]+N[0]*.7,(y0+y1)/2,m[1]+N[1]*.7]),np.array([d[0],0,d[1]])*max(h,.6),np.array([0,(y1-y0)/2,0])))
    return o
def lamps(B,L):
    """原廠夜間燈光網格（發光面、光暈）搬到新球場的燈板上"""
    def put(names,quads):
        ms=[m for n in names for m in B.mats(n)]
        if not ms or not quads:return 0
        for m,Q in zip(ms,np.array_split(np.array(quads,float),len(ms))):
            e=m['mesh'];assert e['stride']==16,(e['name'],e['stride'])
            if not len(Q):continue
            v=np.zeros((len(Q)*4,16),np.uint8);v[:,:12]=Q[...,:3].reshape(-1,3).astype('<f4').view(np.uint8).reshape(-1,12);v[:,12:]=Q[...,3:].reshape(-1,2).astype('<f2').view(np.uint8).reshape(-1,4);b=np.arange(len(Q))[:,None]*4;t=np.concatenate([b+[0,1,2],b+[0,2,3]]);t=np.concatenate([t,t[:,::-1]]);p=Q[...,:3].reshape(-1,3);B.mesh(e,v.tobytes(),t,p.min(0)-.1,p.max(0)+.1)
        return len(quads)
    def grid(c,r,u,a,b):   # 左右、上下對稱的 2×2；貼圖外緣(0)→中心(1)
        o=[]
        for sx in(-1,1):
            for sy in(-1,1):o.append([[*(c+r*sx*x+u*sy*y),a+(b-a)*(1-x),a+(b-a)*(1-y)] for x,y in((0,0),(1,0),(1,1),(0,1))])
        return o
    n=[]
    for back,sh,ha in((0,['02_light_shade_ngt'],['03_halation_light_ngt']),(1,['04_light_shade_1st_ngt','04_light_shade_3rd_ngt'],['05_halation_light_ngt'])):
        S=[];A=[]
        for c,r,u in L:
            if (c[2]>0)!=back:continue
            w,h=np.linalg.norm(r),np.linalg.norm(u);d=r/w;U=np.array([0,1.,0])
            for sx in(-1,1):S.append([[*(c+d*sx*(w*1.12+.8)*x+U*(h*1.35+.6)*y),.983-.966*x,.5-.49*y] for x,y in((0,-1),(1,-1),(1,1),(0,1))])
            A+=grid(c,d*(w+8+h),U*(8+h*1.6),.0155,.984)
        n.append((put(sh,S),put(ha,A)))
    print('   燈光：外野側 發光面/光暈',n[0],'本壘側',n[1])
def tess(g,f,L=3.):
    """推移量不一致的大三角形先切小，推完才會和座椅貼合"""
    A=np.concatenate([g['pos'],g['norm'],g['uv']],2).astype(float);done=[]
    for _ in range(7):
        d=f(A[...,:3])-A[...,:3];e=np.linalg.norm(A[:,[1,2,0],:3]-A[:,[0,1,2],:3],axis=2);var=np.linalg.norm(d-d[:,[1,2,0]],axis=2).max(1);m=(e.max(1)>L)&(var>.08);done.append(A[~m]);A=A[m]
        if not len(A):break
        k=e[m].argmax(1);i=np.arange(len(A));a,b,c=A[i,k],A[i,(k+1)%3],A[i,(k+2)%3];q=(a+b)/2;A=np.concatenate([np.stack([a,q,c],1),np.stack([q,b,c],1)])
    A=np.concatenate(done+[A]);g.update(pos=f(A[...,:3]).astype('f4'),norm=A[...,3:6].astype('f4'),uv=A[...,6:8])
