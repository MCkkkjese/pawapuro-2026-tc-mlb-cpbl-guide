"""python build.py <chk regex> [名稱]：翻一組貼圖 → new/<md5>.npy＋cmp/<名稱>_N.png（每個不同詞塊一格：上原下新）"""
import live,sys,re,os,pickle,json,numpy as np
from live import Live;from dec import *;from eng import *;import eng
from cells import C,T;from tr import tr;from work import V
from PIL import Image,ImageDraw;from multiprocessing import Pool
import importlib.util
O=pickle.load(open('seg.pkl','rb'));EX=pickle.load(open('補格.pkl','rb')) if os.path.exists('補格.pkl') else {}   # {md5:[(x0,y0,x1,y1,日文,繁中)]} 併塊補翻
FIX={l.rsplit('|',1)[0]:json.loads(l.rsplit('|',1)[1]) for l in open('fix.txt') if '|' in l}   # {hash or md5@x,y: {tc:, 參數}}
FR=[(re.compile(k[2:]),v) for k,v in FIX.items() if k.startswith('檔:')]
def hist(c):
    c=c.reshape(-1,4).astype(int);al=c[:,3];w=np.where(al>100,al,0)/255.;q=np.clip(c[:,:3]//32,0,7);h=np.bincount(q[:,0]*64+q[:,1]*8+q[:,2],w,512).reshape(8,8,8)
    for ax in range(3):
        p=np.pad(h,[(1,1) if i==ax else (0,0) for i in range(3)]);s=lambda a_,b_:tuple(slice(a_,b_) if i==ax else slice(None) for i in range(3));h=p[s(1,-1)]*.5+(p[s(0,-2)]+p[s(2,None)])*.25
    return h/max(h.sum(),1e-6)
def sim(p,q):return float(np.minimum(hist(p),hist(q)).sum())
def edge(c):
    al=c[...,3];S=(al>110).astype(np.uint8)
    if (al<40).sum()<40:return None
    d=cv2.distanceTransform(np.pad(S,1,constant_values=1),cv2.DIST_L2,3)[1:-1,1:-1];e=(S>0)&(d>0)&(d<=2.5)
    return c[e] if e.sum()>40 else None
def half(c):return int(((c[...,3]>25)&(c[...,3]<225)).sum())
def score(a,c):
    s=1.2*sim(a,c);e=edge(a)
    if e is not None:
        f=edge(c);s+=.7*(sim(e,f) if f is not None else 0)-.55
    return s-1.2*max(0,(half(c)-half(a)*1.3)/max(1,(a[...,3]>110).sum())-.02)
DM='DM' in os.environ;DL=[]
def job(ms):
    L=Live();o=[]
    for m in ms:
        r=V[m];a=decode(L.read(r[0]),r);b=a.copy();fins=[];pend=[];blk={(g[0],g[1]):g[4] for g in O.get(m,[])};n=0
        ov=lambda q:any(min(q[2],v[2])-max(q[0],v[0])>.3*(q[2]-q[0]) and min(q[3],v[3])-max(q[1],v[1])>.3*(q[3]-q[1]) for v in EX.get(m,[]))
        for q in [q for q in C.get(m,[]) if not ov(q)]+[(*v[:5],1.,'補',v[5]) for v in EX.get(m,[])]:
            x0,y0,x1,y1,t,cf,src=q[:7];k=blk.get((x0,y0)) if src=='塊' else None
            key=k or f'{m[:8]}@{int(x0)},{int(y0)}';fx=dict(FIX.get(key[:6] if '@' not in key else key[:4]+key[8:],FIX.get('文:'+t,{})));fx={**next((v for rx_,v in FR if rx_.match(r[0])),{}),**fx};FX0=dict(fx);plate=False;tc=fx.pop('tc',q[7] if len(q)>7 else tr(t))
            if (not tc and 'tc' not in FX0) or fx.pop('skip',0):continue
            box=(x0,y0,x1,y1);bh,bw=y1-y0,x1-x0
            if k:
                h=bh+0;s=min(4,max(1,72/h)) if h<72 else max(.4,min(1,96/h));u=[v for v in T[k] if v[1]>=.3][0]
                ob=(x0-1-18+u[2]/s,y0-1-12+u[3]/s,x0-1-18+u[4]/s,y0-1-12+u[5]/s)
                if (ob[2]-ob[0])<.8*bw or (ob[3]-ob[1])<.55*bh:box=tuple(max(lo,min(hi,v)) for v,lo,hi in zip(ob,(x0,y0,x0,y0),(x1,y1,x1,y1)))
                e=np.concatenate([a[int(y0)+1,int(x0):int(x1),3],a[int(y1)-2,int(x0):int(x1),3],a[int(y0):int(y1),int(x0)+1,3],a[int(y0):int(y1),int(x1)-2,3]])
                sg=a[int(y0):int(y1),int(x0):int(x1),3]>90;rc=sg[int(bh*.12):int(bh*.88)].mean(1);al_=a[int(y0):int(y1),int(x0):int(x1),3];plate=rc.min()>.8 and sg.mean()>.86 and (al_[sg]<235).mean()<.1
                if plate and 'trans' not in fx:fx['trans']=False;box=tuple(max(lo,min(hi,v)) for v,lo,hi in zip(ob,(x0,y0,x0,y0),(x1,y1,x1,y1)))
                if 'trans' not in fx:fx['trans']=not((e>90).mean()>.62 or (ob[2]-ob[0])<.62*bw)
            elif 'h' not in fx and src!='補':fx['h']=max(8,int(bh*.84))
            b=a.copy();cr=a[int(y0):int(y1),int(x0):int(x1),3];tf_=(cr<25).mean()
            if min(cr.shape)<5:continue
            if 'trans' not in FX0 and not plate:      # 膠囊／橫幅底框：上下緣是直線 → 底框要留著
                so=cr>12;mid=so[int(bh*.2):int(bh*.8)];cw=so[:,int(bw*.12):int(bw*.88)];hh=cw.shape[0]
                top=np.argmax(cw,0);bot=np.argmax(cw[::-1],0)
                if mid.size and mid.mean()>.97 and cw.any(0).all() and np.ptp(top)<=1 and np.ptp(bot)<=1:fx['trans']=False;FX0['trans']=False
            if 'trans' not in FX0 and not plate and tf_>(.2 if src=='塊' else .08):fx['trans']=True;FX0['trans']=True
            if 'box' in fx:box=tuple(fx.pop('box'))
            f=fx.pop('font_','黑' if False else '圓')
            if tc and k and tc[0] in '←→↑↓↘↙★●■※•♥♪' and t[0]!=' ' and 'box' not in fx and not plate and tc[-1]!='★':
                cs=a[int(y0):int(y1),int(x0):int(x1),3].max(0)<100;w_=np.where(cs[int(bh*.35):int(bh*1.7)])[0]
                if len(w_):
                    st_=int(bh*.35)+w_[0]
                    while st_<bw-4 and cs[st_]:st_+=1
                    if st_<bw*.5:x0_=x0+st_;box=(x0_,y0,x1,y1);tc=tc[1:]
            if tc and '｜' in tc:
                n_=tc.count('｜')+1;cs=a[int(y0):int(y1),int(x0):int(x1),3].max(0)<60;g_=[];i_=0
                while i_<len(cs):
                    if cs[i_]:
                        j_=i_
                        while j_<len(cs) and cs[j_]:j_+=1
                        g_.append((j_-i_,i_,j_));i_=j_
                    else:i_+=1
                if tc[0]=='｜':g_=sorted((v for v in g_ if v[1]>4 and v[2]<bw-4),key=lambda v:-abs((v[1]+v[2])/2-bw*.235))
                else:g_=sorted(g_)
                cut=sorted(g_[::-1][:n_-1],key=lambda v:v[1]);xs_=[0]+[v for t_ in cut for v in t_[1:]]+[int(bw)]
                if len(cut)==n_-1:fx['multi']=[[xs_[2*i],0,xs_[2*i+1],bh,tt] for i,tt in enumerate(tc.split('｜'))]
                else:tc=tc.replace('｜',' ')
            if 'multi' in fx:
                for rx0,ry0,rx1,ry1,tt in fx.pop('multi'):
                    if tt:
                        fitrep(a.copy(),(x0+rx0,y0+ry0,x0+rx1,y0+ry1),tt,jp=t,font_=f,**fx)
                        if fitrep.fin:fins.append(fitrep.fin)
                z=1
            else:
                best=(-1,None,None);z=None;t0=fx.get('trans')
                for i,alt in enumerate([{},{'ringtol':400},{'pol':'亮'},{'pol':'暗'},{'near':[255,255,255]},{'w':max(2,int(bh*.07))},*([{'trans':not t0}] if t0 is not None and not (k and plate) and 'trans' not in FX0 else [])]):
                    c_=b.copy();p_={**alt,**fx} if 'trans' not in alt else {**fx,**alt}
                    Kd={}
                    try:z_=replace(c_,box,tc,font_=f,_C=Kd,**p_)
                    except Exception as e:z_=None
                    if not z_ or not replace.box:continue
                    g=replace.box;cv=min(1,(g[2]-g[0])/max(1,(box[2]-box[0])*(1 if src=='框' else .97)))*min(1,(g[3]-g[1])/(.62*(box[3]-box[1])))
                    if cv<.6:continue
                    s_=(slice(int(y0),int(y1)),slice(int(x0),int(x1)));sc=min(cv,.86)+score(a[s_],c_[s_])+(.06 if i==0 else 0)
                    if not np.isfinite(sc):continue
                    if tc and Kd:
                        X_,Y_,_,_=crop(Kd,box,p_,a.shape[1],a.shape[0]);dp=depth(Kd,X_,Y_,a)
                        if dp is not None and dp<-.3:sc-=.6
                        m_=Kd['v'][0];al_2=a[Y_:Y_+m_.shape[0],X_:X_+m_.shape[1]];S_=(al_2[...,3]>110)&(cv2.dilate(m_.astype(np.uint8),np.ones((3,3),np.uint8))>0)
                        if (al_2[...,3]<25).mean()>.03 and m_[S_].mean()>.9:      # 整塊不透明區都當字身，但裡面明明有好幾種顏色＝漏掉描邊
                            v_=al_2[S_][:,:3].astype(float);lu=v_@[.299,.587,.114]
                            if eng.otsu(lu)[1]>900 or eng.otsu(v_[:,1])[1]>1500:sc-=.45
                    if sc>best[0]:best=(sc,c_,z_,p_)
                if best[1] is not None and best[0]>=.35:
                    c_=b.copy();z=fitrep(c_,box,tc,jp=t,font_=f,**best[3]);fins+=[fitrep.fin] if fitrep.fin else []
            n+=1;pend.append((key,t,tc,x0,y0,x1,y1,z))
        b=compose(a,fins)
        if DM:      # 只量「擦到離字很遠的地方」的比例，不存圖
            for K,bx,tt,pp in fins:
                X_,Y_,_,_=crop(K,bx,pp,a.shape[1],a.shape[0]);c0=K['c'];s0=a[Y_:Y_+c0.shape[0],X_:X_+c0.shape[1]].astype(float);m_=K['v'][0];h_=bx[3]-bx[1]
                pm=lambda z:np.concatenate([z[...,:3]*z[...,3:]/255,z[...,3:]],2)
                go=np.abs(pm(c0)-pm(s0)).max(2)>30;dm=cv2.distanceTransform((~m_).astype(np.uint8),cv2.DIST_L2,5);far=go&(dm>max(7,.32*h_))
                DL.append((float(far.sum()/max(1,go.sum())),int(far.sum()),r[0],m,[float(v) for v in bx],tt))
            continue
        for key,t,tc,x0,y0,x1,y1,z in pend:
            X0,Y0,X1,Y1=[int(v) for v in (max(0,x0-6),max(0,y0-6),min(a.shape[1],x1+6),min(a.shape[0],y1+6))]
            o.append((r[0],key,t,tc,a[Y0:Y1,X0:X1],b[Y0:Y1,X0:X1].copy(),None if z else '沒找到字',sim(a[int(y0):int(y1),int(x0):int(x1)],b[int(y0):int(y1),int(x0):int(x1)])))
        if n:np.save(f'new/{m}.npy',b)
    return o
def jobx(ms):
    o=[]
    for m in ms:
        try:
            o+=job([m])
            if DM:open(f'dmg/{os.getpid()}.jsonl','a').writelines(json.dumps(x,ensure_ascii=False)+'\n' for x in DL);DL.clear()
        except Exception as e:print('!!',m,V[m][0],repr(e),flush=True)
    return o
if __name__=='__main__':
    os.makedirs('new',exist_ok=True);os.makedirs('cmp',exist_ok=True)
    rx=re.compile(sys.argv[1]);nm=sys.argv[2];ms=sorted((m for m in {*C,*EX} if rx.search(V[m][0])),key=lambda m:V[m][0])
    ms=[m for m in ms if m in EX or any(tr(q[4]) for q in C[m])];S={}
    if 'REST' in os.environ:ms=[m for m in ms if not os.path.exists(f'new/{m}.npy')]
    if 'MD' in os.environ:md=set(os.environ['MD'].split());ms=[m for m in ms if m[:8] in md]
    with Pool(int(os.environ.get('NP',8))) as p:R=[x for o in p.imap(jobx,[ms[i:i+2] for i in range(0,len(ms),2)]) for x in o]
    if DM:sys.exit()
    err=[x for x in R if x[6]];sh=[]
    for x in R:
        if x[4] is not None and x[1] not in S:S[x[1]]=1;sh.append(x)
    W,H=1560,1900;pg=0;im=None
    F=ImageFont.truetype('/System/Library/Fonts/Supplemental/Songti.ttc',11)
    def new():
        i=Image.new('RGB',(W,H),(70,0,70));return i,ImageDraw.Draw(i)
    im,d=new();x=y=0;rh=0;last=''
    def save():
        global pg
        im.crop((0,0,W,min(H,y+rh+4))).save(f'cmp/{nm}_{pg}.png');pg+=1
    if 'LOW' in os.environ:sh=sorted((x for x in sh if x[6] or x[7]<float(os.environ['LOW'])),key=lambda x:x[7])
    ONLY=set(sys.argv[3].split()) if len(sys.argv)>3 else None
    for c,k,t,tc,p,q,e,sm in sh:
        if ONLY and (k[:6] if '@' not in k else k[:4]+k[8:]) not in ONLY:continue
        h,w=p.shape[:2];s=min(1.0 if h>30 else 1.4,44/h*1.0 if h>44 else 9,380/w);sz=(max(6,int(w*s)),max(6,int(h*s)))
        cw=max(sz[0],78)+4;ch=sz[1]*2+16
        if x+cw>W:x=0;y+=rh+3;rh=0
        if y+ch>H:save();im,d=new();x=y=0;rh=0
        im.paste(Image.fromarray(flat(p)).resize(sz,3),(x,y+12));im.paste(Image.fromarray(flat(q)).resize(sz,3),(x,y+14+sz[1]))
        d.text((x,y),k[:6] if '@' not in k else k[:4]+k[8:],font=F,fill=(255,60,60) if e else (0,255,120));x+=cw;rh=max(rh,ch)
    save();json.dump([[x[0],x[1],x[2],x[3],x[6],round(x[7],3)] for x in R],open(f'cmp/{nm}.json','w'),ensure_ascii=False)
    print(len(ms),'張',len(R),'處；不同',len(sh),'頁',pg,'錯',len(err),[(x[0],x[2],x[6]) for x in err[:12]])
