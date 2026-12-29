"""把新球場（The Show／台灣）做成遊戲用的 D/N 球場檔。
共用：groups(材質清單) → 併圖 → 遮蔽寫入法線 → build_chk → 重鋪場地（草、紅土、色彩圖）"""
import sys,os,re,struct,hashlib,contextlib,io,numpy as np,cv2
H=os.path.dirname(os.path.abspath(__file__));R_=H+'/../';sys.path[:0]=[H,R_+'球場工具v2',R_+'libs',R_+'球場預覽',R_+'台灣球場']
import inject_v2 as I,chkmodel,txlib,cpbl_assets,build_cpbl_mod,unify_turf_dirt as U,scene as SC,光影,修正
from PIL import Image,ImageDraw,ImageFont
OUT=H+'/輸出';os.makedirs(OUT,exist_ok=True)
I.TEX_TPL[2048]=(12,5594624,4,(0,4194304,5242880,5505024,5570560,5586944,5591040,5592064,5592576,5593088,5593600,5594112))
def area(p):return np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)/2
def cutout(im,uv,p):
    """面積加權：真的取樣到透明處的比例（圖集空白處不算）"""
    h,w=im.shape[:2];b=np.random.RandomState(0).dirichlet([1,1,1],16);q=np.einsum('kj,tjc->tkc',b,uv);a=im[np.floor(q[...,1]*h).astype(int)%h,np.floor(q[...,0]*w).astype(int)%w,3];ar=area(p);return float(((a<128).mean(1)*ar).sum()/max(ar.sum(),1e-9))
def square(im):
    h,w=im.shape[:2];s=int(2**np.ceil(np.log2(max(h,w,64))));return im if (h,w)==(s,s) else cv2.resize(im,(s,s),interpolation=cv2.INTER_CUBIC)
def pack(gs,size=1024,pad=6):
    """小圖原尺寸併進一張大圖（貨架排列）；放不下的退回"""
    gs=sorted(gs,key=lambda g:(-g['img'].shape[0],-g['img'].shape[1]));A=np.zeros((size,size,4),np.uint8);x=y=rh=0;ok=[];no=[]
    for g in gs:
        h,w=g['img'].shape[:2];W,H_=w+2*pad,h+2*pad
        if x+W>size:x=0;y+=rh;rh=0
        if W>size or y+H_>size:no.append(g);continue
        A[y:y+H_,x:x+W]=cv2.copyMakeBorder(g['img'],pad,pad,pad,pad,cv2.BORDER_REPLICATE);u=g['uv']-np.floor(g['uv'].min(1,keepdims=True)+1e-3);u=np.clip(u,0,1)
        ok.append(dict(g,uv=(u*[w,h]+[x+pad,y+pad])/size));x+=W;rh=max(rh,H_)
    return A,ok,no
def join(gs,key,img,alpha):
    c=lambda k:np.concatenate([g[k] for g in gs]);return dict(key=key,names=[n for g in gs for n in g['names']],pos=c('pos'),norm=c('norm'),uv=c('uv'),img=img,alpha=alpha,gain=gs[0].get('gain',1),glow=False)
def fits(g):
    u=g['uv']-np.floor(g['uv'].min(1,keepdims=True)+1e-3);return u.max()<1.02
def reduce(gs,nslot,nalpha):
    """一區的群組數壓到槽數以下：最不起眼的小圖先併"""
    size=1024;tag=gs[0]['region']
    tot=lambda:len(gs)
    flat=[g for g in gs if not g['alpha'] and not g['glow'] and not fits(g) and g['img'][...,:3].reshape(-1,3).std(0).max()<FLAT]
    for g in flat:   # 會重複鋪貼但幾乎單色 → 取平均色小格
        g['img']=np.full((16,16,4),255,np.uint8)|0;g['img'][...,:3]=g['src'][...,:3].reshape(-1,3).mean(0).round();g['uv']=np.full_like(g['uv'],.5)
    for al,cap_,size in((1,256,1024),(0,256,1024),(0,512,2048),(0,1024,2048)):
        c=[g for g in gs if bool(g['alpha'])==bool(al) and not g['glow'] and fits(g) and not str(g['key']).startswith('併') and max(g['img'].shape[:2])<=cap_];c.sort(key=lambda g:area(g['pos']).sum()*g['img'].shape[0]);n=0
        while c and (len(gs)>nslot-3 if not al else (len([g for g in gs if g['alpha']])>max(4,nalpha-1))):
            px=0;take=[]
            while c and px+(c[0]['img'].shape[0]+12)*(c[0]['img'].shape[1]+12)<size*size*.72:g=c.pop(0);px+=(g['img'].shape[0]+12)*(g['img'].shape[1]+12);take.append(g)
            if len(take)<2:break
            A,ok,no=pack(take,size);ids={id(g) for g in take};gs=[g for g in gs if id(g) not in ids]+no+[dict(join(ok,f'併{al}{cap_}{n}@{tag}',A,bool(al)),region=tag,src=A)];n+=1
    if len(gs)>nslot-3:   # 透明的招牌、燈具再併一次
        take=[g for g in gs if g['alpha'] and not g['glow'] and fits(g) and not str(g['key']).startswith('併') and max(g['img'].shape[:2])<=1024]
        if len(take)>1:
            A,ok,no=pack(take,2048)
            if len(ok)>1:ids={id(g) for g in take};gs=[g for g in gs if id(g) not in ids]+no+[dict(join(ok,f'併透@{tag}',A,True),region=tag,src=A)]
    n=0
    while len(gs)>nslot-3:   # 還是太多：會發光的螢幕、招牌也併（保持發光）
        c=sorted([g for g in gs if g['glow'] and g.get('boost',1) in(0,1) and not g['alpha'] and fits(g) and not str(g['key']).startswith('併')],key=lambda g:g['img'].shape[0]*g['img'].shape[1]);px=0;take=[]
        while c and px+(c[0]['img'].shape[0]+12)*(c[0]['img'].shape[1]+12)<2048*2048*.72:g=c.pop(0);px+=(g['img'].shape[0]+12)*(g['img'].shape[1]+12);take.append(g)
        if len(take)<2:break
        A,ok,no=pack(take,2048)
        if len(ok)<2:break
        ids={id(g) for g in take};gs=[g for g in gs if id(g) not in ids]+no+[dict(join(ok,f'併光{n}@{tag}',A,False),region=tag,src=A,glow=True,boost=max(g.get('boost',1) for g in ok))];n+=1
    return gs
LD=np.array([.1,.95,.3]);LD/=np.linalg.norm(LD)
def shade(gs,occ,sun=(.30,.85,.42),k=1.):
    """遮蔽 → 法線：被遮住的頂點把法線轉離光源，遊戲算出來就會暗。k=強度"""
    occ=np.ascontiguousarray(occ.reshape(-1,9),'<f4');光影.C.build(光影.g(occ),len(occ));shade.keep=occ
    for g in gs:
        if g['glow'] or g.get('far'):continue
        p=g['pos'];c=p.mean(1,keepdims=True);n=g['norm']/np.maximum(np.linalg.norm(g['norm'],axis=2,keepdims=True),1e-6)
        fn=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);fn/=np.maximum(np.linalg.norm(fn,axis=1,keepdims=True),1e-9)
        t=n.mean(1);z=np.linalg.norm(t,axis=1)<.3;t[z]=fn[z];f=fn*np.sign((fn*t).sum(1,keepdims=True)+1e-9)
        q=(p*.86+c*.14)+f[:,None]*.04;o=vis(q.reshape(-1,3),np.repeat(f,3,0),sun).reshape(-1,3,2)
        s=(n@LD);b=np.clip(.45*o[...,0]+.55*o[...,1],0,1);s2=np.where(s>0,s*(1-k*(1-b)),s)
        e=n-s[...,None]*LD;L=np.linalg.norm(e,axis=2,keepdims=True);side=np.cross(LD,[0,0,1.]);e=np.where(L>1e-3,e/np.maximum(L,1e-6),side/np.linalg.norm(side));g['norm']=(s2[...,None]*LD+np.sqrt(np.clip(1-s2**2,0,1))[...,None]*e).astype('f4');g['vis']=o
def nightshade(gs,occ,LP):
    """夜間：每個面受燈柱照到多少（含遮蔽）→ 寫進法線；背光處保留環境光"""
    if not LP:return [g['norm'] for g in gs]
    occ=np.ascontiguousarray(occ.reshape(-1,9),'<f4');光影.C.build(光影.g(occ),len(occ));T=np.array([0,0,-38.]);L=[]
    for c,r,u in LP:   # 燈前 1.5 公尺，不被自己的燈架擋住
        d=T-c;d/=np.linalg.norm(d);L.append([*(c+d*1.5),float(np.linalg.norm(r)*np.linalg.norm(u))])
    L=np.array(L,'<f4');L[:,3]=np.clip(L[:,3]/np.median(L[:,3]),.5,2);L[:,3]*=1/L[:,3].sum();K=[]
    G0=np.array([[x,.05,z] for x in range(-40,41,10) for z in range(-80,1,10)],'<f4');e=dict(sky=(0,0,0),bounce=(0,0,0),sun=(0,0,0),dir=(0,1,0),lamps=L,md=1e4,lampc=(1,1,1))
    for _ in range(12):   # 場內平均照到 .35，調燈的強度
        m=光影.trace(G0,np.broadcast_to(np.array([0,1.,0],'<f4'),G0.shape),e,1)[:,0].mean()
        if abs(m-.35)<.02:break
        L[:,3]*=np.clip(.35/max(m,1e-5),.05,60)
    o=[]
    for g in gs:
        if g.get('glow') or g.get('far') or g.get('slot') in('p00','far'):o.append(g['norm']);continue
        p=g['pos'];fn=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);fn/=np.maximum(np.linalg.norm(fn,axis=1,keepdims=True),1e-9);c=p.mean(1,keepdims=True);q=(p*.86+c*.14)+fn[:,None]*.05
        E=光影.trace(q.reshape(-1,3),np.repeat(fn,3,0),e,1)[:,0].reshape(-1,3);s=np.clip(.30+.70*E/.45,.30,1.)*np.clip(.55+.45*(g['norm']@LD),.5,1) if 0 else np.clip(.28+.72*E/.42,.28,1.)
        n=np.repeat(fn[:,None],3,1);x=n-(n@LD)[...,None]*LD;l=np.linalg.norm(x,axis=2,keepdims=True);side=np.cross(LD,[0,0,1.]);x=np.where(l>1e-3,x/np.maximum(l,1e-6),side/np.linalg.norm(side));o.append((s[...,None]*LD+np.sqrt(np.clip(1-s**2,0,1))[...,None]*x).astype('f4'))
    print('   夜間受光 燈',len(L),'場內平均',round(float(m),2));return o
def vis(P,N,sun,nh=64):
    r=光影.trace(P,N,dict(sky=(1,0,0),bounce=(0,0,0),sun=(0,1,0),dir=sun,lamps=None,md=1e4),nh);return r[:,:2].clip(0,1)
FLAT=4.5
WIDE=63.   # 標竿外側的看台也放進永遠會畫的外野區，打者視角旁邊才不會空一塊
UP,SIDE,NUP,NSIDE=.62,.86,.98,1.3
def tint(g,night):
    im=g['img'].astype('f4');u=float((np.abs(np.cross(g['pos'][:,1]-g['pos'][:,0],g['pos'][:,2]-g['pos'][:,0])[:,1])).sum()/max(2*area(g['pos']).sum(),1e-9))
    k=(NUP*u+NSIDE*(1-u) if night else UP*u+SIDE*(1-u))*g['gain']
    if g['glow']:k=(1.5 if night else .8)
    if g.get('far') and night:k*=.35
    o=im.copy();c=im[...,:3]*k;
    if night and g.get('fen') and not g['glow']:r_,g_=im[...,0:1],im[...,1:2];c=np.where((g_>r_*1.15)&(g_<150),c*.68,c)   # 芬威的深綠色牆，夜間不要變淺藍綠
    if night and not g['glow'] and not g.get('sign'):c=np.where(c>140,140+38*(1-np.exp(-(c-140)/38)),c)   # 夜間水泥、鋼架最多淺灰，不要整片純白
    o[...,:3]=np.where(c>200,200+55*(1-np.exp(-(c-200)/55)),c);return o.clip(0,255).astype(np.uint8)
def outer(c):
    """遊戲分界（日職原廠 7 座 98.7% 吻合）：從 (0,-25) 看，中外野左右 58 度以內才是外野組（p03/p07/外野觀眾）；其餘內野組，跟球鏡頭會整組隱藏"""
    c=np.asarray(c,float);return (np.abs(np.degrees(np.arctan2(c[...,0],-(c[...,2]+25))))<=58)&(np.hypot(c[...,0],c[...,2])>25)
def crowdyaw(P,Y):
    """觀眾依面向角自動隱藏（門檻 90~130 度）：內野組觀眾轉到 <=85、外野組 >=135，才會和看台一起藏／一起留"""
    v=np.arctan2(np.sin(Y),-np.cos(Y));a=np.degrees(np.abs(v));o=outer(P);a=np.where(o,np.maximum(a,135),np.minimum(a,85));w=np.radians(a)*np.where(v<0,-1,1);return np.arctan2(np.sin(w),-np.cos(w))
def slit(g):
    """跨過內外野分界線的三角形沿線切開，收起內野看台時邊緣才整齊"""
    K=[k for k in('pos','norm','uv','vis') if k in g];n=[g[k].shape[2] for k in K];A=np.concatenate([np.asarray(g[k],float) for k in K],2);w=np.radians(58)
    for sg in(1,-1):
        nx,nz=np.cos(w)*sg,np.sin(w);d=A[...,0]*nx+(A[...,2]+25)*nz;x=(d.min(1)<-.02)&(d.max(1)>.02)&(A[...,0].mean(1)*sg>10)&(np.hypot(A[...,0],A[...,2]).max(1)>25)
        if not x.any():continue
        B,e=A[x],d[x];pos=e>0;odd=np.where(pos.sum(1)==1,pos.argmax(1),(~pos).argmax(1));r=np.arange(len(B));i,j,k=odd,(odd+1)%3,(odd+2)%3;P,Q,R=B[r,i],B[r,j],B[r,k];f=lambda a,b,ea,eb:a+(b-a)*np.clip(ea/np.where(np.abs(ea-eb)<1e-9,1e-9,ea-eb),0,1)[:,None];M=f(P,Q,e[r,i],e[r,j]);N=f(P,R,e[r,i],e[r,k])
        T=np.concatenate([np.stack([P,M,N],1),np.stack([M,Q,R],1),np.stack([M,R,N],1)]);ar=np.linalg.norm(np.cross(T[:,1,:3]-T[:,0,:3],T[:,2,:3]-T[:,0,:3]),axis=1);A=np.concatenate([A[~x],T[ar>1e-6]])
    o=0;h=dict(g)
    for k,c in zip(K,n):h[k]=A[...,o:o+c].astype(g[k].dtype);o+=c
    return h
def regions(gs):
    o=[]
    for g in gs:
        if g.get('far'):o.append(dict(g,region='out',key=g['key']+'@out'));continue
        g=slit(g);c=g['pos'].mean(1);m=outer(c)
        for r,w in(('out',m),('in',~m)):
            if w.any():o.append(dict(g,region=r,key=g['key']+'@'+r,**{k:g[k][w] for k in('pos','norm','uv','vis') if k in g}))
    return o
class Body:
    """改已完成的球場檔：換網格、換貼圖"""
    def __init__(s,b):
        s.M=chkmodel.parse(b);P=s.M['P'];s.sizes=list(P['sizes']);s.start=P['start_off'];s.hdr=bytearray(b[:s.start]);s.gpu=[];o=s.start;s.b=b
        for z in s.sizes:s.gpu.append(bytes(b[o:o+z]));o+=z
        s.tail=b[o:];s.T={t['idx']:t for t in s.M['tex']}
    def mats(s,k):return [m for m in s.M['mats'] if m['mesh'] and k in m['mesh']['name']]
    def ids(s,m):return [x for x in struct.unpack_from('<16H',s.hdr,m['off']+12) if x!=0xffff]
    def tdict(s,i):t=s.T[i];c=t['chunk'];w,h=struct.unpack_from('<II',s.hdr,c+0x40);return dict(t,w=w,h=h,blob=s.sizes[t['slot']],bh=struct.unpack_from('<I',s.hdr,c+0xDC)[0])
    def img(s,i):t=s.tdict(i);return SC.dec(s.gpu[t['slot']],dict(t,fmt=75),0)
    def setimg(s,i,a):t=s.tdict(i);assert a.shape[:2]==(t['h'],t['w']),(a.shape,t['w'],t['h']);e=cpbl_assets.encode_bc7_swizzle(np.ascontiguousarray(a),t,orig_body=bytes(s.hdr));assert len(e)==t['blob'];s.gpu[t['slot']]=bytes(e)
    def mesh(s,me,vb,tris,mn,mx):
        n=len(tris);x=np.empty((n,6),np.int64);x[:,:3]=tris;x[:,3]=x[:,4]=tris[:,2];x[:-1,5]=tris[1:,0];x[-1,5]=tris[-1,2];b=vb+x.astype('<u2').tobytes();b+=b'\0'*(-len(b)%16);i=me['slot_idx'];s.gpu[i]=b;s.sizes[i]=len(b)
        c=me['chunk_pos'];ch=s.hdr[c:c+me['chunk_sz']];ga=ch.find(b'GADR');vo=ch.find(b'VTX0',ga);so=ch.find(b'STRP',vo);w=struct.pack_into
        w('<6f',s.hdr,c+0x24,*map(float,mn),*map(float,mx));w('<I',s.hdr,c+ga+8,0);w('<I',s.hdr,c+ga+28,len(vb));w('<I',s.hdr,c+vo+8,len(vb)//me['stride']);w('<I',s.hdr,c+so+8,n*6)
    def done(s):
        for i,z in enumerate(s.sizes):struct.pack_into('<I',s.hdr,28+i*4,z)
        o=bytearray(s.hdr)+b''.join(s.gpu)+s.tail;struct.pack_into('<I',o,0x0C,len(o));return bytes(o)
def carve(T,poly):
    """三角形群（水平面）減去凸多邊形 poly[(x,z)]（逆時針）"""
    o=[];todo=[t[:,[0,2]] for t in T];c=poly.mean(0);R=np.hypot(*(poly-c).T).max()
    for t in todo:
        if t[:,0].min()>c[0]+R or t[:,0].max()<c[0]-R or t[:,1].min()>c[1]+R or t[:,1].max()<c[1]-R:o.append(t);continue
        for a,b in zip(poly,np.roll(poly,-1,0)):
            n=np.array([b[1]-a[1],a[0]-b[0]]);n=n if (c-a)@n<0 else -n;d=(t-a)@n;I_=[];O_=[]
            for i in range(len(t)):
                j=(i+1)%len(t)
                (O_ if d[i]>=0 else I_).append(t[i])
                if d[i]*d[j]<0:q=t[i]+(t[j]-t[i])*d[i]/(d[i]-d[j]);O_.append(q);I_.append(q)
            for k in range(1,len(O_)-1):o.append(np.array([O_[0],O_[k],O_[k+1]]))
            t=np.array(I_)
            if len(t)<3:break
    q=np.zeros((len(o),3,3));q[...,[0,2]]=np.array(o);return q
def hull(p):
    p=cv2.convexHull(np.asarray(p,'f4').reshape(-1,1,2))[:,0].astype(float);return p
def ground(body,raw,grass,dirt,night,turf='02_turf.geo',soil='00_soil.geo',mow=None,shadow=None,keep_r=36.,hide=(),merge=None):
    """草皮／紅土網格換成新球場的外形；全場色彩圖重畫（內野沿用原廠筆觸）"""
    B=Body(body);O=chkmodel.parse(raw);om={m['mesh']['name']:m for m in O['mats'] if m['mesh']};mt=[m for m in B.mats('p01_ground') if m['mesh']['name'].endswith(turf)][0];ms=[m for m in B.mats('p01_ground') if m['mesh']['name'].endswith(soil)][0]
    def fit(m):
        e=om[m['mesh']['name']]['mesh'];v=np.frombuffer(raw,np.uint8,e['v_cnt']*68,e['v_off']).reshape(-1,68);p=v[:,:12].copy().view('<f4');X=np.c_[p[:,0],p[:,2],np.ones(len(p))];h=lambda o:np.linalg.lstsq(X,v[:,o:o+4].copy().view('<f2').astype(float),rcond=None)[0];return v[len(v)//2].copy(),h(24),h(32)
    q=[m for m in O['mats'] if m['mesh'] and re.search(r'ground__0\d_bbox\.geo',m['mesh']['name'])][0]['mesh'];h=hull(np.frombuffer(raw,np.uint8,q['v_cnt']*q['stride'],q['v_off']).reshape(-1,q['stride'])[:,:12].copy().view('<f4')[:,[0,2]]);mv=None
    if merge:   # 本壘圈改由紅土網格鋪、投手丘形狀併進紅土網格（不可改材質貼圖數，會閃退）
        e=[m for m in O['mats'] if m['mesh'] and merge in m['mesh']['name']][0]['mesh'];v=np.frombuffer(raw,np.uint8,e['v_cnt']*e['stride'],e['v_off']).reshape(-1,e['stride']);mv=v[:,:24].copy().view('<f4').astype(float);x=np.frombuffer(raw,'<u2',e['i_cnt'],e['i_off']).astype(int);q3=np.stack([x[:-2],x[1:-1],x[2:]],1);q3=q3[(q3[:,0]!=q3[:,1])&(q3[:,1]!=q3[:,2])&(q3[:,0]!=q3[:,2])];mound=mv[:,:3][q3];mh=hull(mv[:,[0,2]]);dirt=carve(dirt,mh);grass=carve(grass,mh)
    else:dirt=carve(dirt,h)
    grass=carve(grass,h);grass[...,1]=0;dirt[...,1]=0
    if merge:dirt=np.concatenate([dirt,mound]);print('   投手丘併入紅土 三角',len(mound),'高',mound[...,1].max().round(2))
    for m,T,y in((ms,(dirt if keep_r==0 else np.concatenate([grass-[0,.2,0],dirt])),-.012),(mt,grass,-.012)):   # 略低於原廠白線、壘包，避免搶畫
        T=T.copy();T[...,1]+=y;n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])[:,1];T=T[np.abs(n)>1e-7];n=n[np.abs(n)>1e-7];T[n<0]=T[n<0][:,::-1]
        row,d,c=fit(m);P=T.reshape(-1,3).astype('<f4');u,ix=np.unique(P.round(4),axis=0,return_inverse=True);assert len(u)<65000;v=np.tile(row,(len(u),1));v[:,:12]=u.astype('<f4').view(np.uint8).reshape(-1,12);v[:,12:24]=np.tile(np.array([0,1,0],'<f4'),(len(u),1)).view(np.uint8);X=np.c_[u[:,0],u[:,2],np.ones(len(u))]
        if mv is not None and m is ms:k=np.flatnonzero(u[:,1]>.005-.012);dd=((u[k,None]-mv[None,:,:3])**2).sum(2).argmin(1);v[k,12:24]=mv[dd,3:6].astype('<f4').view(np.uint8).reshape(-1,12)
        v[:,24:28]=(X@d).astype('<f2').view(np.uint8).reshape(-1,4)
        for o in(28,32,36,40):v[:,o:o+4]=(X@c).astype('<f2').view(np.uint8).reshape(-1,4)
        t=ix.reshape(-1,3);t=t[(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2])];t=np.concatenate([t,t[:,[0,2,1]]]);B.mesh(m['mesh'],v.tobytes(),t,u.min(0),u.max(0));print('   場地',m['mesh']['name'][-22:],'頂點',len(u),'三角',len(t)//2)
    for h_ in hide:
        for m in B.mats(h_):
            e=m['mesh'];k=e['slot_idx'];o=e['v_off']-e['gpu_off'];b=bytearray(B.gpu[k]);v=np.frombuffer(b,np.uint8,e['v_cnt']*e['stride'],o).reshape(-1,e['stride']).copy();v[:,:12]=np.tile(np.array([0,-500,0],'<f4'),(len(v),1)).view(np.uint8);b[o:o+v.size]=v.tobytes();B.gpu[k]=bytes(b);struct.pack_into('<6f',B.hdr,e['chunk_pos']+0x24,-.5,-500.5,-.5,.5,-499.5,.5);print('   隱藏',e['name'][-24:])
    # 細節圖（甲子園草、廣島土）
    kg,kd=U.load_ref_textures();dt=None
    for m in B.mats('p01_ground'):
        nl=m['mesh']['name'].lower();i=B.ids(m)[0]
        if any(k in nl for k in U.GRASS_KEYS):B.setimg(i,U.make_detail_img(kg,B.tdict(i)['w'],night))
        elif any(k in nl for k in U.DIRT_KEYS):
            if dt is None:dt=i;B.setimg(i,U.make_detail_img(kd,B.tdict(i)['w'],night))
            else:struct.pack_into('<H',B.hdr,m['off']+12,dt)
    mac=set()
    for m in B.mats('p01_ground'):
        i=struct.unpack_from('<H',B.hdr,m['off']+18)[0]
        if i in B.T and '_lym' in B.T[i]['name']:mac.add(i)
    main=struct.unpack_from('<H',B.hdr,ms['off']+18)[0]
    for i in mac-{main}:   # 本壘圈、投手丘：全是土，不分草土
        q=B.img(i);l=q[...,:3].astype(float)@[.299,.587,.114];q[...,:3]=(np.clip(l/max(np.median(l),1),.7,1.32)[...,None]*(U.HIROSHIMA_MACRO_RGB_NIGHT if night else U.HIROSHIMA_MACRO_RGB)).clip(0,255);B.setimg(i,q)
    a=U.recolor_macro_map(B.img(main),night=night);W=a.shape[0];_,_,c=fit(ms)
    A=c[:2].T;j,k=np.meshgrid((np.arange(W)+.5)/W,(np.arange(W)+.5)/W);xz=np.linalg.solve(A,np.stack([j.ravel()-c[2,0],k.ravel()-c[2,1]])).T.reshape(W,W,2);px=lambda T:((np.c_[T[...,0].ravel(),T[...,2].ravel()]@A.T+c[2])*W*16-8).round().astype(np.int32).reshape(-1,3,2)
    G=np.zeros((W,W),np.uint8);D=G.copy()
    for s_ in((0,0),(-W,0),(0,-W),(W,0),(0,W)):
        for t in px(grass):cv2.fillConvexPoly(G,t+np.array(s_)*16,255,cv2.LINE_AA,4)
    G=cv2.dilate(G,np.ones((3,3),np.uint8));G=cv2.GaussianBlur(G,(5,5),0)/255.
    kg_,kd_=(U.KOSHIEN_MACRO_RGB_NIGHT,U.HIROSHIMA_MACRO_RGB_NIGHT) if night else (U.KOSHIEN_MACRO_RGB,U.HIROSHIMA_MACRO_RGB)
    x,z=xz[...,0],xz[...,1];nz=1+光影_noise(W,.035,1.2,3)+光影_noise(W,.02,.2,4)
    st=mow(x,z) if mow else 1.;gr=(nz*st)[...,None]*kg_;di=(1+光影_noise(W,.045,1.1,8)+光影_noise(W,.025,.2,9))[...,None]*kd_
    new=gr*G[...,None]+di*(1-G[...,None]);old=a[...,:3].astype(float)
    # 內野紅土：原廠踩踏痕跡、壘線保留；草／土判定不一致的地方改用新的
    og=(old[...,1]>old[...,0]);line=(old.min(2)>150);r=np.hypot(x,z+19);w=np.clip((keep_r-r)/6,0,1)*((og==(G>.5))&~line)*(G<.5);w=cv2.GaussianBlur(w.astype('f4'),(5,5),0)[...,None];new=new*(1-w)+old*w
    if shadow is not None and not night:
        q=vis(np.stack([x[::8,::8].ravel(),0*x[::8,::8].ravel()+.05,z[::8,::8].ravel()],1),np.broadcast_to([0,1.,0],(x[::8,::8].size,3)),shadow,48).reshape(W//8,W//8,2);f=cv2.resize((1-.42*(1-q[...,1])*1.-.22*(1-q[...,0])).astype('f4'),(W,W),interpolation=cv2.INTER_CUBIC);new*=cv2.GaussianBlur(f,(9,9),0)[...,None]
    a[...,:3]=new.clip(0,255);B.setimg(main,a);return B.done(),a
def 光影_noise(n,amp,b,seed):
    import kit
    return np.asarray(kit.fract(n,n,amp,b,seed),float).reshape(n,n)
FT='/System/Library/Fonts/Supplemental/Arial Narrow Bold.ttf'
def ribbon(txt,w=1024,h=128,fg=(255,176,40),bg=(8,9,11)):
    f=FT if os.path.exists(FT) else '/System/Library/Fonts/Helvetica.ttc';a=Image.new('RGB',(w,h),bg);d=ImageDraw.Draw(a);s=int(h*.72);F=ImageFont.truetype(f,s)
    while d.textlength(txt,F)>w*.94:s-=2;F=ImageFont.truetype(f,s)
    d.text((w/2,h/2),txt,font=F,fill=fg,anchor='mm');a=np.array(a);a[::4]=a[::4]*.6;a[:,::4]=a[:,::4]*.6;return np.dstack([a,np.full((h,w),255,np.uint8)])
def crowd(raw,P,Y,quads,seed=7):
    """座位點 → SPECT；quads：每段看台 4 角，給走道網貼合用"""
    import spect_seats as S
    P,Y=np.asarray(P,float),np.asarray(Y,float);Y=crowdyaw(P,Y);S.fenway_seat_points=lambda g,**k:(P,Y);T=np.concatenate([quads[:,[0,1,2]],quads[:,[0,2,3]]]);g=[dict(names=['crowd'],pos=T)];b,n=S.build(raw,g);r=S.fix_aisles(b,g);return (r if r is not None else b),n
def finish(gs,occ,stem,label,shadow,grass,dirt,mow,turf,soil,out=OUT,lamps=None,**kw):
    """groups → D/N 檔"""
    bake(gs);shade(gs,occ);gs=regions(gs);rdi=build_cpbl_mod.RepackRdiIndex();raws={c:rdi.read_chk(c+stem+'.CHK')[1] for c in 'DN'}
    RR=[]
    for c in 'DN':M=chkmodel.parse(raws[c]);I.detect_flags(M);RR.append(I.pick_region_slots(M,raws[c])[2])
    part=lambda m:m['mesh']['name'].split('_')[1];NA={r:min(sum(part(m) in('p06','p07','p00') for m in R[r]['alpha']) for R in RR) for r in('out','in')};I.assign_regions=assign;o=[]
    for r in('out','in'):
        q=[g for g in gs if g['region']==r]
        for i,g in enumerate(q):
            if r=='out' and g['alpha'] and g.get('fill') is not None:   # 外野主體不處理透明 → 空隙填水泥色
                im=g['img'].copy();im[...,:3]=np.where(im[...,3:]<128,np.array(g['fill'],np.uint8),im[...,:3]);im[...,3]=255;q[i]=dict(g,img=im,src=im,alpha=False)
        n0=len(q);S=min(len(R[r]['opaque'])+len(R[r]['alpha']) for R in RR)-1;q=reduce(q,S,NA[r]);assert len(q)<=S,(r,len(q),S,[(g['key'],bool(g['alpha']),bool(g['glow']),bool(fits(g)),g['img'].shape[:2],g['names'][0][:18]) for g in q]);print(label,r,'材質',n0,'→',len(q),'槽',S,'透明',sum(bool(g['alpha']) for g in q),'三角',sum(len(g['pos']) for g in q));behind(q,occ);q=tight(q,min(sum(part(m) in('p06','p07') for m in R[r]['alpha']) for R in RR),r);o+=q
    for c in 'DN':
        nn=nightshade(o,occ,lamps) if c=='N' else [g['norm'] for g in o];G=[dict(g,norm=x,img=square(tint(g,c=='N')),alpha=bool(g['alpha'])) for g,x in zip(o,nn)]+([__import__('環境').dome(kw['pan'],c=='N')] if kw.get('pan') else [修正.sky()] if c=='N' else []);b,rep=I.build_chk(raws[c],G,c+stem);b,mac=ground(b,raws[c],grass,dirt,c=='N',turf,soil,mow,shadow,kw.get('keep_r',36.),kw.get('hide',()),kw.get('merge'))
        if c=='N' and lamps:B=Body(b);修正.lamps(B,lamps);b=B.done()
        check(b,raws[c]);open(f'{out}/{c}{stem}.CHK','wb').write(b);cv2.imwrite(f'{out}/{c}{stem}_場地色彩.jpg',mac[...,2::-1]);print(label,c,'完成',round(len(b)/1e6,1),'MB')

def check(b,raw):
    """材質的貼圖數、著色器必須和原廠一致，否則遊戲會閃退"""
    A,B_=chkmodel.parse(raw),chkmodel.parse(b);assert len(A['mats'])==len(B_['mats']);nt=len(B_['tex'])
    for m,n in zip(A['mats'],B_['mats']):
        ia,ib=(np.array(struct.unpack_from('<16H',r,x['off']+12)) for r,x in((raw,m),(b,n)));assert ((ia==0xffff)==(ib==0xffff)).all(),('貼圖數不同',m['mesh'] and m['mesh']['name']);assert (ib[ib!=0xffff]<nt).all();assert not m['mesh'] or '_p01_' not in m['mesh']['name'] or raw[m['off']+0x2c0:m['off']+728]==b[n['off']+0x2c0:n['off']+728],('著色器不同',m['mesh']['name'])
def behind(gs,occ,eye=(0,2,7)):
    """透明物件背後（從打者看過去）有多少比例是別的實體，而不是天空"""
    T=occ.reshape(-1,3,3).astype(float);A=T[:,0];e1=T[:,1]-A;e2=T[:,2]-A;t=np.array(eye,float)-A;q=np.cross(t,e1)
    for g in gs:
        if not g['alpha']:continue
        c=g['pos'].mean(1);a=area(g['pos']);i=np.argsort(-a)[:40];h=0
        for j in i:
            d=c[j]-np.array(eye);p=np.cross(d,e2);det=(e1*p).sum(1);det=np.where(np.abs(det)<1e-9,1e-9,det);u=(t*p).sum(1)/det;v=(q@d)/det;w=(e2*q).sum(1)/det;h+=a[j]*bool(((u>=0)&(v>=0)&(u+v<=1)&(w>1.001)).any())
        g['behind']=h/a[i].sum()
def retile(g,S=512,cap=6000):
    """重複鋪貼 → 圖案先鋪成大張、面沿接縫切開，之後就能進圖集"""
    im=g['img'];h,w=im.shape[:2];a,b=max(1,S//w),max(1,S//h);A=np.concatenate([g['pos'],g['norm'],g['uv']/[a,b]],2).astype(float)
    if np.ceil(np.ptp(A[...,6],axis=1)).sum()+np.ceil(np.ptp(A[...,7],axis=1)).sum()>cap*2:return g
    A=cutlines(cutlines(A,1,6),1,7);A=A[area(A[...,:3])>1e-7]
    if len(A)>cap:return g
    im=np.tile(im,(b,a,1));u=A[...,6:8]-np.floor(A[...,6:8].mean(1,keepdims=True));return dict(g,pos=A[...,:3].astype('f4'),norm=A[...,3:6].astype('f4'),uv=np.clip(u,0,1),img=im,src=im)
def bake(gs,near=.35):
    """貼在牆面上的透明標誌：背後牆面的顏色合成進貼圖，改成不透明（遊戲裡透明處會變色塊）"""
    O=[g for g in gs if not g['alpha'] and not g['glow'] and not g.get('far')];T=np.concatenate([g['pos'] for g in O]).astype(float);UV=np.concatenate([g['uv'] for g in O]);K=np.repeat(np.arange(len(O)),[len(g['pos']) for g in O]);lo,hi=T.min(1),T.max(1);n=0;left=[]
    for g in gs:
        if not g['alpha'] or g['glow'] or g.get('far') or not fits(g):continue
        p=g['pos'].astype(float);u=g['uv']-np.floor(g['uv'].min(1,keepdims=True)+1e-3);h,w=g['img'].shape[:2];acc=np.zeros((h,w,3));cnt=np.zeros((h,w));ar=area(p);A0=ar.sum();hit=0;k=max(1,max(h,w)//256)
        c=np.flatnonzero(((lo<p.max((0,1))+.5)&(hi>p.min((0,1))-.5)).all(1))
        if len(c)==0:continue
        A,e1,e2=T[c,0],T[c,1]-T[c,0],T[c,2]-T[c,0]
        for t in np.argsort(-ar)[:600]:
            q=u[t]*[w,h];x0,y0=np.maximum(np.floor(q.min(0)),0).astype(int);x1,y1=np.minimum(np.ceil(q.max(0)),[w,h]).astype(int);X,Y=np.meshgrid(np.arange(x0,x1,k)+.5,np.arange(y0,y1,k)+.5);X,Y=X.ravel(),Y.ravel()
            d=(q[1,1]-q[2,1])*(q[0,0]-q[2,0])+(q[2,0]-q[1,0])*(q[0,1]-q[2,1])
            if abs(d)<1e-9 or len(X)==0:continue
            a=((q[1,1]-q[2,1])*(X-q[2,0])+(q[2,0]-q[1,0])*(Y-q[2,1]))/d;b=((q[2,1]-q[0,1])*(X-q[2,0])+(q[0,0]-q[2,0])*(Y-q[2,1]))/d;m=(a>-.02)&(b>-.02)&(a+b<1.02);X,Y,a,b=X[m],Y[m],a[m],b[m]
            if len(X)==0:X,Y=np.array([q[:,0].mean()]),np.array([q[:,1].mean()]);a=b=np.array([1/3])
            W=a[:,None]*p[t,0]+b[:,None]*p[t,1]+(1-a-b)[:,None]*p[t,2];N=np.cross(p[t,1]-p[t,0],p[t,2]-p[t,0]);N/=np.linalg.norm(N)+1e-12
            f=((lo[c]<p[t].max(0)+near)&(hi[c]>p[t].min(0)-near)).all(1)&(np.abs((np.cross(e1,e2)@N))>.9*np.linalg.norm(np.cross(e1,e2),axis=1));f=np.flatnonzero(f)
            if len(f)==0:continue
            pv=np.cross(N,e2[f]);det=(e1[f]*pv).sum(1);det=np.where(np.abs(det)<1e-12,1e-12,det);s=W[:,None]-A[f][None];uu=(s*pv).sum(2)/det;qq=np.cross(s,e1[f][None]);vv=(qq@N)/det;ww=(qq*e2[f]).sum(2)/det;ok=(uu>-.01)&(vv>-.01)&(uu+vv<1.01)&(np.abs(ww)<near);dd=np.where(ok,np.abs(ww),9.);j=dd.argmin(1);good=dd[np.arange(len(j)),j]<9;hit+=ar[t]*good.mean()
            for r in np.unique(j[good]):
                m=good&(j==r);id_=c[f[r]];z=UV[id_];im=O[K[id_]]['img'];uvw=(1-uu[m,r]-vv[m,r])[:,None]*z[0]+uu[m,r][:,None]*z[1]+vv[m,r][:,None]*z[2];H,W_=im.shape[:2];col=im[np.floor(uvw[:,1]*H).astype(int)%H,np.floor(uvw[:,0]*W_).astype(int)%W_,:3].astype(float)*O[K[id_]].get('gain',1)/g.get('gain',1);yy,xx=np.minimum(Y[m].astype(int),h-1),np.minimum(X[m].astype(int),w-1);np.add.at(acc,(yy,xx),col);np.add.at(cnt,(yy,xx),1)
        if hit/A0<.8:left.append((g['key'],round(hit/A0,2),round(A0,1)));continue
        r=max(3,2*k+1)|1
        for _ in range(12):
            if (cnt>0).all():break
            a2,c2=cv2.boxFilter(acc,-1,(r,r),normalize=False),cv2.boxFilter(cnt,-1,(r,r),normalize=False);z=cnt==0;acc[z],cnt[z]=a2[z],c2[z];r=r*2+1
        bg=acc/np.maximum(cnt,1e-9)[...,None]
        if (cnt<=0).any():bg[cnt<=0]=acc.sum((0,1))/cnt.sum()
        al=g['img'][...,3:].astype(float)/255;im=g['img'].copy();im[...,:3]=(g['img'][...,:3]*al+bg*(1-al)).clip(0,255);im[...,3]=255;g.update(img=im,src=im,alpha=False);n+=1
    print('貼牆標誌合成不透明',n,'組；仍需透明',sorted(left,key=lambda x:-x[2]))
def tight(gs,n,reg):
    """背後有東西的透明組壓到 n 組以內：原尺寸拼進 2048 圖集"""
    lim=.3 if reg=='out' else -1;hot=[g for g in gs if g['alpha'] and g.get('behind',0)>lim]
    if len(hot)<=n:return gs
    new=[retile(g) if not fits(g) and not g['glow'] else g for g in hot];sw={id(a):b for a,b in zip(hot,new)};gs=[sw.get(id(g),g) for g in gs];hot=new
    c=sorted([g for g in hot if fits(g) and not g['glow']],key=lambda g:g['img'].shape[0]*g['img'].shape[1]);k=0
    while len(hot)>n and len(c)>1:
        px=0;take=[]
        while c and px+(c[0]['img'].shape[0]+12)*(c[0]['img'].shape[1]+12)<2048*2048*.8 and len(hot)-len(take)+1>n:g=c.pop(0);px+=(g['img'].shape[0]+12)*(g['img'].shape[1]+12);take.append(g)
        if len(take)<2:break
        A,ok,no=pack(take,2048);ids={id(g) for g in take};m=dict(join(ok,f'透{k}@{reg}',A,True),region=reg,src=A,behind=max(g.get('behind',0) for g in ok));gs=[g for g in gs if id(g) not in ids]+no+[m];hot=[g for g in hot if id(g) not in ids]+no+[m];k+=1
    print('   透明組併後',reg,len(hot),'好槽',n,[(g['key'],g['img'].shape[:2],fits(g)) for g in hot]);return gs
def assign(groups,R,label):
    """p06/p07 透明正確；p00 最先畫（只能放背後是天空的）；p02/p03 的透明旗標在遊戲裡無效，不用"""
    A_=[];part=lambda m:m['mesh']['name'].split('_')[1]
    q0=sorted([m for r in('out',) for m in R[r]['opaque'] if part(m)=='p00'],key=lambda m:m['off'])
    for g in [g for g in groups if g.get('slot')=='p00']:assert q0,(label,'沒有 p00 不透明槽');A_.append((g,q0.pop(0)));groups=[x for x in groups if x is not g];print('  夜空 →',A_[-1][1]['mesh']['name'])
    for reg in('sky','out','in'):
        gs=[g for g in groups if g['region']==reg];ag=sorted([g for g in gs if g['alpha']],key=lambda g:-g.get('behind',0));og=sorted([g for g in gs if not g['alpha']],key=lambda g:-len(g['pos']));used={m['off'] for _,m in A_};fr=lambda k:[m for m in R[reg][k] if m['off'] not in used];al=fr('alpha')
        good=[m for m in al if part(m) in('p06','p07')];far=[m for m in al if part(m)=='p00'];S=good+far;assert len(ag)<=len(S),(label,reg,'透明',len(ag),'槽',len(S));A_+=list(zip(ag,S));bad=[(g['key'],round(g.get('behind',0),2)) for g in ag[len(good):] if g.get('behind',0)>.3]
        pool=sorted(fr('opaque'),key=lambda m:part(m)=='p00')+[m for m in al if part(m) in('p02','p03')]+S[len(ag):];assert len(og)<=len(pool),(label,reg,len(og),len(pool));A_+=list(zip(og,pool));print(f'  [{label}] {reg}: 透明 {len(ag)}（好槽 {len(good)}、遠景槽 {len(far)}）實體 {len(og)}／{len(pool)}',('放遠景槽但背後有東西 '+str(bad)) if bad else '')
    return A_
def fence(occ,a0=-45,a1=45,step=1.5,hmax=13.):
    """從本壘水平射線量外野牆：[(x,前方距離,牆高)]"""
    T=occ.reshape(-1,3,3).astype(float);T=T[(T[...,2].min(1)<-30)];A=T[:,0];e1=T[:,1]-A;e2=T[:,2]-A;o=[]
    for a in np.arange(a0,a1+.01,step):
        d=np.array([np.sin(np.radians(a)),0,-np.cos(np.radians(a))]);p=np.cross(d,e2);det=(e1*p).sum(1);k=np.abs(det)>1e-9;rr=[]
        for h in np.arange(.35,hmax+.1,.25):
            t=np.array([0,h,0])-A[k];u=(t*p[k]).sum(1)/det[k];q=np.cross(t,e1[k]);v=(q@d)/det[k];w=(e2[k]*q).sum(1)/det[k];z=w[(u>=-1e-6)&(v>=-1e-6)&(u+v<=1+1e-6)&(w>60)];rr.append((h,z.min() if len(z) else 999))
        r0=min(rr[0][1],rr[1][1]);top=rr[0][0]
        for h,r in rr:
            if r>r0+.9:break
            top=h
        o.append([r0*np.sin(np.radians(a)),r0*np.cos(np.radians(a)),float(top)+.12])
    o[0][2]=o[1][2];o[-1][2]=o[-2][2];return [tuple(q) for q in o]
def atari(stem,poly,label):
    """外野牆判定檔（內野 40 格原樣不動）"""
    import optimize_all_atari as OA,rdblib;OA.measure_mlb_polyline=lambda *a,**k:poly;raw=rdblib.RdiIndex().read_chk(__import__('別名').name(f'C{stem}.CHK'))[1]   # PFONE4 和 PFONE2 共用同一份
    b,_,n=OA.build_mlb_atari(raw,'',label);c0,_,(nx,ny,nz)=OA.parse_atari_cells(raw);c1,_,_=OA.parse_atari_cells(b);same=0
    for q,w in zip(c0,c1):
        if q[0]//(nx*ny)>=6:
            L=q[4]+q[5]*32-q[1];assert raw[q[1]:q[1]+L]==b[w[1]:w[1]+L];same+=1
    print(label,'牆判定 三角',n,'內野原樣格',same);open(f'{OUT}/C{stem}.CHK','wb').write(b)

def cutlines(A,k,ax=6):
    """三角形 (n,3,8) 沿 uv 的 j/k 線切開"""
    o=[]
    for t in A:
        a,b=np.floor(t[:,ax].min()*k+1e-4),np.ceil(t[:,ax].max()*k-1e-4);P=[t]
        for j in np.arange(a+1,b):
            q=[]
            for p in P:
                d=p[:,ax]*k-j
                if (d>=-1e-6).all() or (d<=1e-6).all():q.append(p);continue
                X,Y=[],[]
                for i in range(len(p)):
                    n=(i+1)%len(p)
                    if d[i]>=0:X.append(p[i])
                    if d[i]<=0:Y.append(p[i])
                    if d[i]*d[n]<0:z=p[i]+(p[n]-p[i])*d[i]/(d[i]-d[n]);X.append(z);Y.append(z)
                q+=[np.array(X),np.array(Y)]
            P=q
        for p in P:o+=[p[[0,i,i+1]] for i in range(1,len(p)-1)]
    return np.array(o)
def folded(g,k):
    """長條貼圖切成 k 段疊成接近正方形；重複鋪貼也沒問題（v 需在 0~1）"""
    A=cutlines(np.concatenate([g['pos'],g['norm'],g['uv']],2).astype(float),k);u=A[...,6]*k;j=np.floor(u.mean(1)+1e-9)[:,None];im=g['img'];h,w=im.shape[:2];W=int(np.ceil(w/k));im=cv2.resize(im,(W*k,h),interpolation=cv2.INTER_CUBIC) if W*k!=w else im;e=.5/h
    v=np.clip(A[...,7],e,1-e);return dict(g,pos=A[...,:3].astype('f4'),norm=A[...,3:6].astype('f4'),uv=np.stack([np.clip(u-j,.5/W,1-.5/W),(j%k+v)/k],-1),img=np.concatenate(np.split(im,k,1),0))
def polys(mask,x0,z0,step):
    """遮罩 → 水平三角形：內部合併成長條，邊緣用等值線切"""
    H_,W_=mask.shape;o=[];m=mask-.5;q=lambda i,j:np.array([x0+j*step,z0+i*step])
    full=(m[:-1,:-1]>0)&(m[:-1,1:]>0)&(m[1:,1:]>0)&(m[1:,:-1]>0);any_=(m[:-1,:-1]>0)|(m[:-1,1:]>0)|(m[1:,1:]>0)|(m[1:,:-1]>0)
    used=np.zeros_like(full)
    for i in range(H_-1):
        j=0
        while j<W_-1:
            if full[i,j] and not used[i,j]:
                e=j
                while e<W_-1 and e-j<16 and full[i,e] and not used[i,e]:e+=1
                n=i+1
                while n<H_-1 and n-i<16 and full[n,j:e].all() and not used[n,j:e].any():n+=1
                used[i:n,j:e]=1;a,b,c,d=q(i,j),q(i,e),q(n,e),q(n,j);o+=[(a,b,c),(a,c,d)];j=e
            else:
                if any_[i,j] and not full[i,j]:
                    C=[(i,j),(i,j+1),(i+1,j+1),(i+1,j)];P=[]
                    for a in range(4):
                        A,B=C[a],C[(a+1)%4];va,vb=m[A],m[B]
                        if va>0:P.append(q(*A))
                        if (va>0)!=(vb>0):P.append(q(*A)+(q(*B)-q(*A))*va/(va-vb))
                    o+=[(P[0],P[k],P[k+1]) for k in range(1,len(P)-1)]
                j+=1
    o=np.array(o);T=np.zeros((len(o),3,3));T[...,[0,2]]=o;return T
def seatplanes(P,Y,da=6.):
    """座位點 → 每段看台的斜面四角（走道網用）"""
    a=np.floor(np.degrees(np.arctan2(P[:,0],-P[:,2]-20))/da);o=[]
    for k in np.unique(a):
        i=np.where(a==k)[0];i=i[np.argsort(P[i,1])];
        for c in np.split(i,np.where(np.diff(P[i,1])>1.2)[0]+1):
            if len(c)<40:continue
            y=np.arctan2(np.sin(Y[c]).mean(),np.cos(Y[c]).mean());f=-np.array([np.sin(y),np.cos(y)]);r_=np.array([-f[1],f[0]]);xz=P[c][:,[0,2]];u,v=xz@r_,xz@f;X=np.c_[v,np.ones(len(v))];s_,b=np.linalg.lstsq(X,P[c,1],rcond=None)[0]
            if not .1<s_<1.2 or np.abs(X@[s_,b]-P[c,1]).mean()>.5:continue
            o.append([[*(r_*A+f*B)[:1],s_*B+b,(r_*A+f*B)[1]] for A,B in((u.min(),v.min()),(u.max(),v.min()),(u.max(),v.max()),(u.min(),v.max()))])
    return np.array(o)
