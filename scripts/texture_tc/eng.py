import warnings;warnings.filterwarnings("ignore")
"""eng.replace(img,box,text,**hint)：學原字的填色/描邊/漸層（依距離與高度取中位色），擦掉後用繁中字型重畫。"""
import numpy as np,cv2,glob,functools,re;cv2.setNumThreads(1)
from PIL import Image,ImageFont,ImageDraw
A='/System/Library/AssetsV2/com_apple_MobileAsset_Font*/*/AssetData/'
_g=lambda n:(glob.glob(A+n) or [None])[0]
FONTS={'圓':(_g('Yuanti.ttc'),3),'黑':(_g('Lantinghei.ttc'),5),'中黑':(_g('Lantinghei.ttc'),3),'細圓':(_g('Yuanti.ttc'),1),'明':(_g('Songti.ttc') or '/System/Library/Fonts/Supplemental/Songti.ttc',2),
 '楷':(_g('Kaiti.ttc'),6),'手':(_g('Hannotate.ttc'),3),'書':(_g('WeibeiTC-Bold.otf'),0),'行':(_g('Xingkai.ttc'),1),'娃':(_g('WawaTC-Regular.otf'),0),'細黑':(_g('PingFang.ttc') ,6)}
@functools.lru_cache(300)
def font(k,s):p,i=FONTS[k];return ImageFont.truetype(p,s,index=i)
@functools.lru_cache(20000)
def has(k,ch):
    f=font(k,60);g=lambda c:(f.getmask(c).getbbox(),bytes(f.getmask(c)))
    return ch.isspace() or (f.getmask(ch).getbbox() is not None and g(ch)!=g('\U000F1234') and g(ch)!=g('\uFFFE'))
def fixt(k,t):
    """字型缺字 → 換同義字形"""
    ALT={'郞':'郎','戶':'户','衞':'衛','詠':'咏','鷄':'雞','爲':'為','峯':'峰','眞':'真','户':'戶','裏':'裡','裡':'裏','强':'強','鉄':'鐵','·':'・','•':'・','＆':'&','！':'!','？':'?','＋':'+'}
    return ''.join(c if has(k,c) else (ALT.get(c,c)) for c in t)
def sdist(m):
    m=m.astype(np.uint8);return cv2.distanceTransform(m,cv2.DIST_L2,5)-cv2.distanceTransform(1-m,cv2.DIST_L2,5)
def otsu(v):
    t,_=cv2.threshold(v.astype(np.uint8).reshape(-1,1),0,255,cv2.THRESH_OTSU);a=v>t
    return t,a.mean()*(1-a.mean())*(v[a].mean()-v[~a].mean())**2 if 0<a.mean()<1 else 0
def fillmask(c,pol=None,trans=None):
    """c: RGBA float 裁切。回傳 (填色遮罩, 是否透明底)"""
    al=c[...,3];S=al>110;H,W=S.shape
    edge=np.concatenate([al[0],al[-1],al[:,0],al[:,-1]]);trans=(edge<60).mean()>.55 if trans is None else trans
    rgb=c[...,:3];ch=[rgb@[.299,.587,.114],rgb[...,0],rgb[...,1],rgb[...,2],rgb.max(2)-rgb.min(2)]
    R=S if trans or .25<S.mean()<.985 else np.ones_like(S)
    if R.sum()<8:return S,trans
    b=max(((*otsu(x[R]),i) for i,x in enumerate(ch)),key=lambda q:q[1]*(1.25 if q[2]==0 else .8 if q[2]==4 else 1));x=ch[b[2]];hi=(x>b[0])&R;lo=R&~hi
    if trans:
        in_=cv2.erode(S.astype(np.uint8),np.ones((3,3),np.uint8))>0
        if b[1]<260:return S,trans          # 單色字
        dep=cv2.distanceTransform(S.astype(np.uint8),cv2.DIST_L2,5);rim=S&(dep<=1.6)
        def peel(m):
            m=m.copy();n,L,st,_=cv2.connectedComponentsWithStats(m.astype(np.uint8),connectivity=4);touch=np.bincount(L[rim&m],minlength=n)
            for i in range(1,n):
                if touch[i]>max(3,.12*st[i,4]):m[L==i]=False
            return m
        def score(m):return -(m&rim).sum()/max(rim.sum(),1)
        if pol is None and max(score(hi),score(lo))<-.3 and max(peel(hi).sum(),peel(lo).sum())<.12*S.sum():return S,trans
        ext=lambda q:np.ptp(np.where(q.any(1))[0])+1 if q.any() else 0
        ph,pl=peel(hi),peel(lo);dq=lambda m:dep[m].mean() if m.sum()>=.1*S.sum() and ext(m)>=.5*ext(S) else -1
        if pol:m=ph if pol=='亮' else pl
        elif max(dq(ph),dq(pl))<0:
            return S,trans
        else:m=ph if dq(ph)>=dq(pl) else pl
        return m,trans
    if pol:return (hi if pol=='亮' else lo),trans
    if not R.all():
        dep=cv2.distanceTransform(np.pad(R,1).astype(np.uint8),cv2.DIST_L2,5)[1:-1,1:-1];rm=R&(dep>1.5)&(dep<=4)
        if rm.sum()>10:return (hi if (hi&rm).sum()<(lo&rm).sum() else lo),trans
    e=lambda m:np.concatenate([m[0],m[-1],m[:,0],m[:,-1]]).mean()
    return (hi if e(hi)<e(lo) else lo),trans
def render(text,k,h,maxw,shear=0,delta=0,ss=4,minsq=.78,track=0):
    """→ 4x 遮罩(bool) ，字高=h(px)。寬度超出先壓窄再縮小"""
    text=fixt(k,text);k=k if all(has(k,c) for c in text) else next((z for z in ('圓','中黑','細黑','黑') if all(has(z,c) for c in text)),k)
    f=font(k,200);x0,y0,x1,y1=f.getbbox('國');sc=h*ss/(y1-y0);lines=text.split('\n')
    w=max(f.getlength(l) for l in lines)+len(text)*track*200;im=Image.new('L',(int(w)+80,int(len(lines)*230)+80));d=ImageDraw.Draw(im)
    for i,l in enumerate(lines):d.text((im.width/2,40-y0+i*225),l,font=f,fill=255,anchor='ma') if len(lines)>1 else d.text((40,40-y0),l,font=f,fill=255)
    a=np.array(im);ys,xs=np.where(a>0)
    if not len(xs):return np.zeros((2,2),bool)
    a=a[max(0,min(ys.min(),40)):max(ys.max()+1,40+(y1-y0)),xs.min():xs.max()+1]
    W=a.shape[1]*sc;mw=maxw*ss-abs(shear)*h*ss;sx=min(1,mw/W);sy=1
    if sx<minsq:sy=sx/minsq;
    a=cv2.resize(a,(max(1,round(W*sx)),max(1,round(a.shape[0]*sc*sy))),interpolation=cv2.INTER_AREA)
    if shear:
        o=int(abs(shear)*a.shape[0]);M=np.float32([[1,-shear,o if shear>0 else 0],[0,1,0]]);a=cv2.warpAffine(a,M,(a.shape[1]+o,a.shape[0]))
    return a>127
def replace(img,box,text,font_='圓',align='c',pol=None,shear=0,w=None,maxw=None,h=None,pad=None,weight=True,dx=0,dy=0,erase=None,bg=None,flat=False,comp=True,shrink=0,trans=None,center=None,ring=None,ringtol=55,style=None,erasebox=None,bgimg=None,near=None,ntol=60,_C=None):
    """img RGBA uint8（就地修改）。box=(x0,y0,x1,y1) 原字範圍。text='' 只擦除"""
    H,W=img.shape[:2];x0,y0,x1,y1=[int(round(v)) for v in box];bh=y1-y0;p=pad if pad is not None else max(3,int(bh*.22))
    X0,Y0,X1,Y1=max(0,x0-p),max(0,y0-p),min(W,x1+p),min(H,y1+p);c=img[Y0:Y1,X0:X1].astype(np.float32).copy();m,tr=(None,None) if _C else fillmask(c,pol,trans)
    if _C:
        img[Y0:Y1,X0:X1]=_C['c0'];replace.box=_C['box'];c=_C['c'].copy();m,mh,mx0,mx1,my0,my1,sd,PI,PO,w,NR=_C['v']
        return _draw(img,c,box,text,font_,align,shear,maxw,h,weight,dx,dy,shrink,center,m,mh,mx0,mx1,my0,my1,PI,PO,w,NR,X0,Y0,X1,Y1,bh,W,H)
    if near is not None:m=(np.abs(c[...,:3]-np.array(near)).max(2)<ntol)&(c[...,3]>110)
    if tr and near is None and (c[...,3]<25).mean()>.03:      # 貼著透明處的外圈（白邊）不是字身
        dT=cv2.distanceTransform(np.pad(c[...,3]>110,1).astype(np.uint8),cv2.DIST_L2,5)[1:-1,1:-1];n,L,st,_=cv2.connectedComponentsWithStats(m.astype(np.uint8))
        if n>2:
            mn=np.full(n,1e9);np.minimum.at(mn,L.ravel(),dT.ravel());ar=st[:,4].astype(float);ar[0]=0
            if ar[mn>=2.5].sum()>.25*ar.sum():m=m&(mn[L]>=1.9)
    replace.box=None
    if m.sum()<6:return None
    # 只留中心落在框內的連通塊
    if comp:
        base=(c[...,3]>110) if tr else m
        n,L,st,ce=cv2.connectedComponentsWithStats(base.astype(np.uint8));K=np.zeros(n,bool);q=max(2,p*.45) if not tr else 1
        for i in range(1,n):
            bx,by,bw,bhh=st[i][:4]
            K[i]=(x0-X0-q<=ce[i][0]<=x1-X0+q and y0-Y0-q<=ce[i][1]<=y1-Y0+q) and (tr or not(bx==0 or by==0 or bx+bw==m.shape[1] or by+bhh==m.shape[0]))
        if not tr:       # 外圈顏色要一致，剔除背景雜塊
            RC={}
            for i in range(1,n):
                if not K[i] or st[i][4]<4:continue
                bx,by,bw,bhh=st[i][:4];q0=max(0,by-3);q1=by+bhh+3;q2=max(0,bx-3);q3=bx+bw+3;k_=(L[q0:q1,q2:q3]==i).astype(np.uint8)
                g=(cv2.dilate(k_,np.ones((5,5),np.uint8))>0)&(cv2.dilate(k_,np.ones((3,3),np.uint8))==0)&~m[q0:q1,q2:q3]
                if g.any():RC[i]=(np.median(c[q0:q1,q2:q3][g],0),st[i][4])
            if RC:
                z=np.repeat(np.array([v[0] for v in RC.values()]),[max(1,v[1]//4) for v in RC.values()],0) if ring is None else np.array([ring]);mz=np.median(z,0)
                for i in range(1,n):
                    if i not in RC or np.abs(RC[i][0]-mz)[:3].max()>ringtol:K[i]=False
        keep=K[L]&base;m=m&keep
        if m.sum()<6:return None
    else:keep=(c[...,3]>110) if tr else m
    ys,xs=np.where(m);my0,my1,mx0,mx1=ys.min(),ys.max()+1,xs.min(),xs.max()+1;mh=my1-my0;replace.box=(X0+mx0,Y0+my0,X0+mx1,Y0+my1)
    sd=sdist(m);out=~m
    # 顏色剖面：外側距離 d × 高度 r
    D=max(2,min(24,int(bh*.45)+2)) if w is None else w+1;NR=1 if flat else min(12,max(1,mh//3))
    yy=np.clip(((np.arange(m.shape[0])-my0)/mh*NR).astype(int),0,NR-1)[:,None].repeat(m.shape[1],1)
    ids=np.clip(np.ceil(-sd),0,D+3).astype(int);dep=np.clip(np.floor(sd),0,3).astype(int)
    own=np.ones_like(m)
    if tr:
        own=keep|(c[...,3]<=110)
    def med(q):return np.median(c[q],0) if q.sum()>=3 else None
    PO=np.full((D+1,NR,4),np.nan);sp=[0]
    for d in range(1,D+1):
        g=out&(ids==d)&own;a_=c[g];yg=yy[g]
        if len(a_)<4:break
        sp.append(float(np.abs(a_-np.median(a_,0)).mean()))
        for r in range(NR):
            q=a_[yg==r];PO[d,r]=np.median(q,0) if len(q)>=3 else np.median(a_,0)
    nd=len(sp)-1
    if w is None:
        if tr:
            w=nd
            for d in range(1,nd+1):
                if np.nanmedian(PO[d,:,3])<25:w=d-1;break
        else:
            w=0
            for d in range(1,nd+1):
                if sp[d]>max(26,sp[1]*1.25) :break
                w=d
            w=min(w,max(2,int(bh*.3)))
            eb=np.median(np.concatenate([c[0],c[-1],c[:,0],c[:,-1]]),0)      # 跟底色一樣的不算描邊
            w=min(w,nd)
            while w>0 and np.abs(np.nanmedian(PO[w],0)-eb).max()<12:w-=1
    w=min(w,nd)
    PI=np.zeros((NR,4));core=m&(sd>min(1.5,np.percentile(sd[m],70)));allm=np.median(c[core],0)
    for r in range(NR):
        q=med(core&(yy==r));PI[r]=q if q is not None else np.nan
    for a_ in(PI,):
        for k in range(4):
            v=a_[:,k];b_=np.isnan(v);a_[:,k]=np.where(b_,np.interp(np.arange(NR),np.arange(NR)[~b_],v[~b_]) if (~b_).any() else allm[k],v)
    def smo(v):          # 去掉逐行跳色（條紋），保留單一階梯與漸層
        n=len(v)
        if n<5:return v
        o=v.copy()
        for _ in range(2):
            pd_=np.concatenate([o[:1]]*2+[o]+[o[-1:]]*2);o=np.median(np.stack([pd_[i:i+n] for i in range(5)]),0)
        g=o[:,:3]@[.299,.587,.114];df=np.diff(g);big=df[np.abs(df)>22]
        if len(big)>1 and (big>0).any() and (big<0).any():     # 來回跳→用較像主色的一群
            t=np.median(c[core][:,:3],0) if core.any() else allm[:3]
            dd=np.abs(o[:,:3]-t).sum(1);k_=dd<=np.median(dd)+1
            for z in range(4):o[:,z]=np.interp(np.arange(n),np.arange(n)[k_],o[k_,z])
        return o
    PI=smo(PI)
    if style is not None:PI,PO,w=[np.copy(v) if hasattr(v,'shape') else v for v in style];NR=len(PI)
    replace.last=(PI,PO,w)
    # 擦除
    if tr:
        er=cv2.dilate(keep.astype(np.uint8),np.ones((3,3),np.uint8),iterations=2)>0
        oth=(c[...,3]>110)&~keep;er&=~cv2.dilate(oth.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)|keep
        far=(sd<-(w+3))&~keep;er&=~far;dk=cv2.distanceTransform((~keep).astype(np.uint8),cv2.DIST_L2,5);er|=(dk<w+9)&(dk<=(cv2.distanceTransform((~oth).astype(np.uint8),cv2.DIST_L2,5) if oth.any() else 1e9));c[er]=0;c[er,:3]=np.nanmedian(PO[max(w,1)],0)[:3] if w else PI.mean(0)[:3]
    else:
        er=sd>-(w+1.5) if erase is None else sd>-erase
        if erasebox:
            q=np.zeros_like(er);q[max(0,erasebox[1]-Y0):max(0,erasebox[3]-Y0),max(0,erasebox[0]-X0):max(0,erasebox[2]-X0)]=1;er&=q
        if bgimg is not None:c[:]=bgimg[Y0:Y1,X0:X1]
        elif bg is not None:c[er]=bg
        else:
            k_=c[~er];u=np.median(k_,0) if len(k_) else c.mean((0,1))
            if len(k_) and np.abs(k_-u).mean()<4:c[er]=u
            else:
                e2=sd>-(w+4);EX=bh*2;wd=img[Y0:Y1,max(0,X0-EX):min(W,X1+EX)].astype(np.float32);we=np.zeros(wd.shape[:2],bool);o_=X0-max(0,X0-EX);we[:,o_:o_+c.shape[1]]=e2
                u_=np.median(c[~er&(c[...,3]>200)],0) if (~er&(c[...,3]>200)).any() else np.zeros(4)
                vr=~we&(wd[...,3]>200)&(np.abs(wd[...,:3]-u_[:3]).max(2)<60);cnt=vr.sum(1);good=False
                if (cnt[er.any(1)]>=6).all() and er.any():
                    rm_=np.array([np.median(wd[y][vr[y]],0) if cnt[y]>=6 else np.zeros(4) for y in range(len(c))]);ok=cnt>=6;res=(np.abs(wd-rm_[:,None])[...,:3].mean(2)*ok[:,None])[vr]
                    if np.median(res)<9 and res.mean()<16:
                        z2=e2&ok[:,None]&(c[...,3]>150);c[z2]=np.repeat(rm_[:,None],c.shape[1],1)[z2];good=True
                if not good:
                  tz=(er|(c[...,3]<=150)).astype(np.uint8);q=cv2.inpaint(c[...,:3].clip(0,255).astype(np.uint8),tz,5,cv2.INPAINT_TELEA);c[...,:3][er]=q[er];rg=(cv2.dilate(er.astype(np.uint8),np.ones((5,5),np.uint8))>0)&~er
                  if not((c[...,3][er]>200).mean()>.97 and (c[...,3][rg]>200).mean()>.85):a_=cv2.inpaint(c[...,3].astype(np.uint8),er.astype(np.uint8),5,cv2.INPAINT_TELEA);c[...,3][er]=a_[er]
    if isinstance(_C,dict):_C.update(c0=img[Y0:Y1,X0:X1].copy(),box=replace.box,c=c.copy(),v=(m,mh,mx0,mx1,my0,my1,sd,PI,PO,w,NR))
    return _draw(img,c,box,text,font_,align,shear,maxw,h,weight,dx,dy,shrink,center,m,mh,mx0,mx1,my0,my1,PI,PO,w,NR,X0,Y0,X1,Y1,bh,W,H)
def _draw(img,c,box,text,font_,align,shear,maxw,h,weight,dx,dy,shrink,center,m,mh,mx0,mx1,my0,my1,PI,PO,w,NR,X0,Y0,X1,Y1,bh,W,H):
    x0,x1=int(round(box[0])),int(round(box[2]))
    if text:
        ss=4;text=text.replace('・','·');fh=h or mh-shrink;fh=int(bh*.86) if not h and mh>.93*bh and w>=2 else fh;replace.fh=fh;mw=maxw or max(mx1-mx0,x1-x0);wide=mw
        T=render(text,font_,fh,wide,shear)
        # 粗細比對
        G=int((w+3)*ss)+8;T=np.pad(T,G)
        if weight:
            sw=lambda M:2*M.sum()/max(1,(M&~cv2.erode(M.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)).sum())
            up=cv2.resize(m.astype(np.uint8),None,fx=ss,fy=ss,interpolation=cv2.INTER_LINEAR)>0;t0,t1=sw(up),sw(T);dl=np.clip((t0-t1)/2,-.018*fh*ss,.016*fh*ss) if len(text)>0 else 0
        else:dl=0
        s=sdist(T)+dl;th,tw=T.shape;ih=th-2*G
        ry=np.clip((np.arange(th)-G)/ih*NR-.5,0,NR-1);r0=np.floor(ry).astype(int);r1=np.minimum(r0+1,NR-1);fr=(ry-r0)[:,None,None]
        lay=np.zeros((th,tw,4),np.float32);inn=s>0
        pi=PI[r0][:,None]*(1-fr)+PI[r1][:,None]*fr;lay+=np.where(inn[...,None],pi,0)
        if w:
            q=np.clip(-s/ss,0,w+.999);d0=np.clip(np.ceil(q),1,w).astype(int);R0=r0[:,None].repeat(tw,1);R1=r1[:,None].repeat(tw,1)
            po=PO[d0,R0]*(1-fr)+PO[d0,R1]*fr;on=(~inn)&(-s/ss<=w);lay+=np.where(on[...,None],np.nan_to_num(po),0)
        pre=lay.copy();pre[...,:3]*=lay[...,3:]/255
        cx={'c':(mx0+mx1)/2,'l':mx0+(tw-2*G)/ss/2,'r':mx1-(tw-2*G)/ss/2}[align]+dx;cy=(my0+my1)/2+dy
        NR=len(PI)
        if center:cx,cy=center[0]-X0,center[1]-Y0
        img[Y0:Y1,X0:X1]=c.clip(0,255).round().astype(np.uint8)
        gx=int(tw/ss/2)+2;gy=int(th/ss/2)+2;U0,V0,U1,V1=[int(v) for v in(max(0,X0+cx-gx),max(0,Y0+cy-gy),min(W,X0+cx+gx+1),min(H,Y0+cy+gy+1))]
        c=img[V0:V1,U0:U1].astype(np.float32);cx+=X0-U0;cy+=Y0-V0;X0,Y0,X1,Y1=U0,V0,U1,V1
        ox=int(round(cx*ss-tw/2));oy=int(round(cy*ss-th/2));cv=np.zeros((c.shape[0]*ss,c.shape[1]*ss,4),np.float32)
        a0,b0=max(0,oy),max(0,ox);a1,b1=min(cv.shape[0],oy+th),min(cv.shape[1],ox+tw);cv[a0:a1,b0:b1]=pre[a0-oy:a1-oy,b0-ox:b1-ox]
        sm=cv.reshape(c.shape[0],ss,c.shape[1],ss,4).mean((1,3));sa=sm[...,3:]/255;ba=c[...,3:]/255
        oa=sa+ba*(1-sa);rgb=(sm[...,:3]+c[...,:3]*ba*(1-sa))/np.maximum(oa,1e-4);z=oa[...,0]>.002;c[...,:3][z]=rgb[z];c[...,3]=oa[...,0]*255
    img[Y0:Y1,X0:X1]=c.clip(0,255).round().astype(np.uint8);return (X0,Y0,X1,Y1)
def mk(fill,rings):
    """手工樣式：fill=[上..下] 顏色；rings=[(色或[上..下],寬),...] 由內往外"""
    f=lambda c:np.array(c if isinstance(c[0],(list,tuple)) else [c],float);NR=12
    g=lambda c:np.stack([np.interp(np.linspace(0,1,NR),np.linspace(0,1,len(c)) if len(c)>1 else [0],c[:,k]) for k in range(3)]+[np.full(NR,255.)],1)
    PI=g(f(fill));w=sum(r[1] for r in rings);PO=np.zeros((w+2,NR,4));d=1
    for c,n in rings:
        for _ in range(n):PO[d]=g(f(c));d+=1
    return PI,PO,w
def stamp(img,center,text,style,h,maxw,font_='黑',shear=0,ss=4,align='c',weight=0.):
    """不看原字，直接用樣式畫"""
    PI,PO,w=style;NR=len(PI);T=render(text,font_,h,maxw-2*w,shear);G=int((w+3)*ss)+8;T=np.pad(T,G);s=sdist(T)+weight*h*ss;th,tw=T.shape
    ry=np.clip((np.arange(th)-G)/(th-2*G)*NR-.5,0,NR-1);r0=np.floor(ry).astype(int);r1=np.minimum(r0+1,NR-1);fr=(ry-r0)[:,None,None];inn=s>0
    lay=np.where(inn[...,None],PI[r0][:,None]*(1-fr)+PI[r1][:,None]*fr,0)
    if w:
        d0=np.clip(np.ceil(-s/ss),1,w).astype(int);R0=r0[:,None].repeat(tw,1);R1=r1[:,None].repeat(tw,1);lay+=np.where(((~inn)&(-s/ss<=w))[...,None],np.nan_to_num(PO[d0,R0]*(1-fr)+PO[d0,R1]*fr),0)
    lay[...,:3]*=lay[...,3:]/255;cx,cy=center;ow=(tw-2*G)/ss/2+w
    if align=='l':cx+=ow
    if align=='r':cx-=ow
    H,W=img.shape[:2];gx=tw/ss/2+2;gy=th/ss/2+2;U0,V0,U1,V1=int(max(0,cx-gx)),int(max(0,cy-gy)),int(min(W,cx+gx+1)),int(min(H,cy+gy+1))
    c=img[V0:V1,U0:U1].astype(np.float32);cv=np.zeros((c.shape[0]*ss,c.shape[1]*ss,4),np.float32);ox=int(round((cx-U0)*ss-tw/2));oy=int(round((cy-V0)*ss-th/2))
    a0,b0,a1,b1=max(0,oy),max(0,ox),min(cv.shape[0],oy+th),min(cv.shape[1],ox+tw);cv[a0:a1,b0:b1]=lay[a0-oy:a1-oy,b0-ox:b1-ox]
    sm=cv.reshape(c.shape[0],ss,c.shape[1],ss,4).mean((1,3));sa=sm[...,3:]/255;ba=c[...,3:]/255;oa=sa+ba*(1-sa);z=oa[...,0]>.002
    c[...,:3][z]=((sm[...,:3]+c[...,:3]*ba*(1-sa))/np.maximum(oa,1e-4))[z];c[...,3]=oa[...,0]*255;img[V0:V1,U0:U1]=c.clip(0,255).round().astype(np.uint8)

def ink(a,e,win,thr=26):
    """a 相對擦除圖 e 有畫東西的範圍（含描邊、陰影）"""
    x0,y0,x1,y1=win;f=lambda z:np.concatenate([z[y0:y1,x0:x1,:3].astype(float)*(z[y0:y1,x0:x1,3:]/255.),z[y0:y1,x0:x1,3:].astype(float)],2)
    m=np.abs(f(a)-f(e)).max(2)>thr
    if m.sum()<6:return None
    ys=np.flatnonzero(m.sum(1)>=2);xs=np.flatnonzero(m.sum(0)>=1)
    return (x0+xs[0],y0+ys[0],x0+xs[-1]+1,y0+ys[-1]+1) if len(ys) and len(xs) else None
KANA=re.compile('[ぁ-んァ-ヴ]')
def fitrep(img,box,text,jp='',**p):
    """replace＋嚴格控制大小：中文含描邊陰影不得超出原字範圍，並對齊原字中心"""
    src=img.copy();K={};fitrep.fin=None;z=replace(img,box,text,_C=K,**p)
    if z:fitrep.fin=(K,box,text,p)
    if not z or not text or 'h' in p and 'center' in p:return z
    fb=replace.box;fh=replace.fh;e=src.copy();q={k:v for k,v in p.items() if k not in('h','dx','dy')}
    if not replace(e,box,'',_C=K,**q):return z
    H,W=src.shape[:2];pd=max(6,int((box[3]-box[1])*.5));win=[int(v) for v in(max(0,min(box[0],z[0])-pd),max(0,min(box[1],z[1])-pd),min(W,max(box[2],z[2])+pd),min(H,max(box[3],z[3])+pd))]
    o=ink(src,e,win)
    if not o or o[3]-o[1]<.6*(fb[3]-fb[1]):o=fb
    else:
        g=max(3,.13*(fb[3]-fb[1]))+(K['v'][9] if K else 0)      # 鄰行連在一起擦掉的不算進原字範圍
        o=(max(o[0],fb[0]-g),max(o[1],fb[1]-g),min(o[2],fb[2]+g),min(o[3],fb[3]+g))
    f=.95 if KANA.search(jp) else 1.;oh,ow=(o[3]-o[1])*f,o[2]-o[0];h=fh;mw=p.get('maxw') or max(fb[2]-fb[0],box[2]-box[0]);dx,dy=p.get('dx',0),p.get('dy',0);al=p.get('align','c');fitrep.r=None
    for i in range(6):
        n=ink(img,e,win)
        if not n:break
        nh,nw=n[3]-n[1],n[2]-n[0];ex=(o[0]+o[2]-n[0]-n[2])/2 if al=='c' else 0;ey=(o[1]+o[3]-n[1]-n[3])/2;fitrep.r=(nh/(o[3]-o[1]),nw/ow)
        if nh<=oh+1 and nw<=ow+1 and abs(ex)<=1 and abs(ey)<=1:break
        if nh>oh+1:h=max(6,min(h-1,round(h*(1-(nh-oh)/max(nh,1)))))
        if nw>ow+1:mw=max(6,mw-(nw-ow)-1)
        dx+=ex;dy+=ey;r={**p,'h':h,'maxw':mw,'dx':dx,'dy':dy};b=src.copy();z2=replace(b,box,text,_C=K,**r)
        if not z2:break
        img[:]=b;z=z2;fitrep.fin=(K,box,text,r)
    return z

def crop(K,box,p,W,H):
    x0,y0,x1,y1=[int(round(v)) for v in box];q=p.get('pad');q=q if q is not None else max(3,int((y1-y0)*.22));return max(0,x0-q),max(0,y0-q),min(W,x1+q),min(H,y1+q)
def compose(a,fins):
    """先把所有原字擦乾淨，再一起畫上新字（上下行不會互相蓋掉）"""
    H,W=a.shape[:2];b=a.copy()
    for K,box,t,p in fins:
        X0,Y0,X1,Y1=crop(K,box,p,W,H);c=K['c'].clip(0,255).round().astype(np.uint8);d=(c!=a[Y0:Y1,X0:X1]).any(2);b[Y0:Y1,X0:X1][d]=c[d]
    for K,box,t,p in sorted(fins,key=lambda f:-(f[1][3]-f[1][1])):      # 大字先畫，小字疊在上面
        if not t:continue
        X0,Y0,X1,Y1=crop(K,box,p,W,H);cur=b[Y0:Y1,X0:X1].copy();replace(b,box,t,_C={**K,'c0':cur,'c':cur.astype(np.float32)},**p)
    return b
def depth(K,X0,Y0,a):
    """字身比周圍深幾 px（離透明處）；負＝把描邊當成字身了。沒有透明處回傳 None"""
    m=K['v'][0];al=a[Y0:Y0+m.shape[0],X0:X0+m.shape[1],3]
    if (al<25).mean()<.03:return None
    P=np.pad(al>25,1);d=cv2.distanceTransform(P.astype(np.uint8),cv2.DIST_L2,5)[1:-1,1:-1];n=(cv2.dilate(m.astype(np.uint8),np.ones((3,3),np.uint8))>0)&~(cv2.dilate(m.astype(np.uint8),np.ones((1,1),np.uint8))>0);r=(cv2.dilate(m.astype(np.uint8),np.ones((7,7),np.uint8))>0)&~(cv2.dilate(m.astype(np.uint8),np.ones((3,3),np.uint8))>0)&(al>110)
    return float(d[m].mean()-d[r].mean()) if r.sum()>20 else None
