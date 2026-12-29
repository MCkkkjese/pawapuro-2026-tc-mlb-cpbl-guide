"""大螢幕畫面：2026 真實打線、成績、官方隊徽、The Show 內建球員照，照大聯盟現場計分板的排法。make(碼,長寬比,種類,隊色對) → RGBA"""
import os,re,functools,unicodedata,numpy as np,cv2
import tex26 as T,螢幕畫面 as M
from romfs import read,IDX
from PIL import Image,ImageDraw,ImageFont
DIN='/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf';W_=(255,255,255);G_=(176,184,194);Y_=(255,206,60)
RIV=M.RIV
SC={'a':(1,0,0,0,0,1,0),'h':(0,1,0,2,0,1,0)}
@functools.lru_cache(None)
def logos():
    b=read('NSW/UI/ART/TEXTURES/LOGO5.TEX');return b,{e['name'].lower():e for e in T.entries(b)}
@functools.lru_cache(None)
def logo(c):
    b,E=logos();c={'WSH':'was','CWS':'cws','ARZ':'az'}.get(c,c.lower());e=next((E[k] for k in(f'logo5_{c}',f'logo5_{c}',f'logo5_{c}'.replace('tb','tam')) if k in E),None)
    if e is None:return None
    a=T.image(b,e);m=a[...,3]>20;y,x=np.where(m);return Image.fromarray(a[y.min():y.max()+1,x.min():x.max()+1])
nz=lambda t:re.sub('[^A-Z]','',unicodedata.normalize('NFD',t.upper()))
@functools.lru_cache(None)
def shots():return {k.rsplit('/',1)[-1][:-4]:k for k in IDX if 'UI/ART/ACTIONSHOTS/' in k}
@functools.lru_cache(None)
def photo(l,f):
    k=shots().get(f'{nz(l)}_{nz(f)}')
    if not k:return None
    b=read(k);a=T.image(b,T.entries(b)[0]);return Image.fromarray(a)
F=functools.lru_cache(None)(lambda z:ImageFont.truetype(DIN,max(7,int(z))))
class C:
    def __init__(s,w,h,a):
        y=np.linspace(0,1,h)[:,None,None];x=np.linspace(0,1,w)[None,:,None];s.im=Image.fromarray((np.array(a,'f4')*(.62-.34*y)*(1.05-.35*np.abs(x-.5))+6).clip(0,255).astype('u1').repeat(1,0) if 1 else None).convert('RGB');s.d=ImageDraw.Draw(s.im);s.w,s.h=w,h
    def t(s,x,y,v,z,c=W_,a='l',mw=None):
        """y＝文字中心；a＝l/m/r"""
        v=str(v);f=F(z)
        while mw and z>8 and s.d.textlength(v,font=f)>mw:z*=.95;f=F(z)
        b=s.d.textbbox((0,0),'H0',font=f);l=s.d.textlength(v,font=f);s.d.text((x-(l/2 if a=='m' else l if a=='r' else 0),y-(b[1]+b[3])/2),v,font=f,fill=tuple(c));return l
    def r(s,x0,y0,x1,y1,c,al=1.):
        x0,y0,x1,y1=[int(round(v)) for v in(x0,y0,x1,y1)]
        if x1<=x0 or y1<=y0:return
        s.im.paste(Image.new('RGB',(x1-x0,y1-y0),tuple(int(v) for v in c)),(x0,y0),Image.new('L',(x1-x0,y1-y0),int(255*al)))
    def g(s,i,x,y,w,h,cover=False,al=1.):
        if i is None:return
        f=(max if cover else min)(w/i.width,h/i.height);j=i.resize((max(1,int(i.width*f)),max(1,int(i.height*f))),Image.LANCZOS)
        if cover:o=(j.width-int(w))//2;j=j.crop((o,0,o+int(w),int(h)))
        A=j.split()[3].point(lambda v:int(v*al));s.im.paste(j.convert('RGB'),(int(x+(w-j.width)/2),int(y+(h-j.height)/2)),A)
class B:
    def __init__(s,c,col):
        s.c,s.o=c,RIV[c];s.a,s.b=col(c);s.oa,_=col(s.o);s.H,s.HP=M.team(c);s.V,s.VP=M.team(s.o);s.star=next((q for q in sorted(s.H,key=lambda x:-float(x['stat']['ops'])) if photo(q['player']['lastName'],q['player']['firstName'])),s.H[0])
    nm=staticmethod(lambda q:q['player']['lastName'].upper())
    def line(s,k,x,y,w,h):
        """逐局比分"""
        r=h/3;cw=w*.62/9;x0=x+w*.2;k.r(x,y,x+w,y+h,(0,0,0),.55)
        for i in range(9):k.t(x0+cw*(i+.5),y+r*.5,i+1,r*.72,G_,'m')
        for i,v in enumerate('RHE'):k.t(x+w*(.86+.05*i),y+r*.5,v,r*.72,Y_,'m')
        for j,(t,q,z) in enumerate(((s.o,SC['a'],(2,5,0)),(s.c,SC['h'],(3,8,1)))):
            yy=y+r*(j+1.5);k.r(x,yy-r/2,x+w*.19,yy+r/2,s.oa if j==0 else s.a,.95);k.g(logo(t),x+w*.005,yy-r*.46,w*.06,r*.92);k.t(x+w*.075,yy,t,r*.86,W_,mw=w*.11)
            for i,v in enumerate(q):k.t(x0+cw*(i+.5),yy,v,r*.86,W_,'m')
            for i,v in enumerate(z):k.t(x+w*(.86+.05*i),yy,v,r*.9,Y_ if i==0 else W_,'m')
    def count(s,k,x,y,w,h):
        n=((('BALL',2,4,(70,210,90)),('STRIKE',1,3,(255,196,40)),('OUT',1,3,(240,60,50))));cw=w/3
        for i,(t,v,m,c) in enumerate(n):
            m-=1;X=x+cw*i;k.t(X+cw*.03,y+h/2,t,min(h*.72,cw*.2),G_);d=min(h*.62,cw*.42/m*.85)
            for j in range(m):q=X+cw*.54+j*cw*.42/m;k.d.ellipse((q,y+h/2-d/2,q+d,y+h/2+d/2),fill=c if j<v else (52,56,62))
    def lineup(s,k,x,y,w,h,home):
        t=s.c if home else s.o;L=s.H if home else s.V;a=s.a if home else s.oa;r=h/11;k.r(x,y,x+w,y+h,(0,0,0),.5);k.r(x,y,x+w,y+r*1.5,a,1);k.g(logo(t),x+w*.02,y+r*.08,w*.17,r*1.34);k.t(x+w*.22,y+r*.75,'STARTING LINEUP',r*1.05,W_,mw=w*.74)
        for i,q in enumerate(L[:9]):
            yy=y+r*(2.02+i);on=home and q is s.star
            if on:k.r(x,yy-r/2,x+w,yy+r/2,s.b if sum(s.b)<600 else (200,160,40),.75)
            k.t(x+w*.09,yy,q['pos'],r*.78,Y_ if not on else W_,'m');k.t(x+w*.19,yy,s.nm(q),r*.86,W_,mw=w*.54);k.t(x+w*.97,yy,q['stat']['avg'],r*.8,G_ if not on else W_,'r')
    def bat(s,k,x,y,w,h,ph=1):
        q=s.star;S=q['stat'];k.r(x,y,x+w,y+h,s.a,.55)
        pw=0
        if ph:pw=min(w*.42,h*.8);k.g(photo(q['player']['lastName'],q['player']['firstName']),x,y,pw,h,cover=True)
        X=x+pw+w*.03;R=w-pw-w*.05;k.t(X,y+h*.11,q['player']['firstName'].upper()+'  ·  '+q['pos'],h*.12,G_,mw=R);k.t(X,y+h*.28,s.nm(q),h*.25,W_,mw=R);k.r(X,y+h*.42,X+R,y+h*.43,s.b if sum(s.b)>200 else W_)
        for i,(l,f) in enumerate((('AVG','avg'),('HR','homeRuns'),('RBI','rbi'),('OPS','ops'),('H','hits'),('SB','stolenBases'))):
            cx=X+R*((i%3)+.5)/3;cy=y+h*(.53+.27*(i//3));k.t(cx,cy,l,h*.09,G_,'m');k.t(cx,cy+h*.12,S[f],h*.17,W_,'m',R/3*.95)
    def pit(s,k,x,y,w,h):
        q=s.VP;S=q['stat'];k.r(x,y,x+w,y+h,s.oa,.6);k.g(logo(s.o),x+w*.01,y+h*.08,h*1.1,h*.84);X=x+h*1.2+w*.02;k.t(X,y+h*.3,'PITCHING',h*.3,G_);k.t(X,y+h*.68,s.nm(q),h*.52,W_,mw=min(w*.3,x+w*.445-X))
        for i,(l,v) in enumerate((('W-L',f"{S['wins']}-{S['losses']}"),('ERA',S['era']),('SO',S['strikeOuts']),('PITCHES',71),('MPH',96))):cx=x+w*(.5+.105*i);k.t(cx,y+h*.26,l,h*.28,G_,'m',w*.095);k.t(cx,y+h*.67,v,h*.5,W_ if l!='MPH' else Y_,'m',w*.09)
def uvasp(q):
    """螢幕面實際長寬比（世界長度 per U ÷ per V）"""
    p=q[...,:3].astype(float);u=q[...,6:8].astype(float);e1,e2=p[:,1]-p[:,0],p[:,2]-p[:,0];a1,a2=u[:,1]-u[:,0],u[:,2]-u[:,0];d=a1[:,0]*a2[:,1]-a1[:,1]*a2[:,0];ok=np.abs(d)>1e-9
    if not ok.any():return 0
    e1,e2,a1,a2,d=e1[ok],e2[ok],a1[ok],a2[ok],d[ok];U=np.linalg.norm((e1*a2[:,1:]-e2*a1[:,1:])/d[:,None],axis=1);V=np.linalg.norm((e2*a1[:,:1]-e1*a2[:,:1])/d[:,None],axis=1);w=np.linalg.norm(np.cross(e1,e2),axis=1);r=U/np.maximum(V,1e-9);i=np.argsort(r);c=np.cumsum(w[i]);return float(r[i][np.searchsorted(c,c[-1]/2)])
OG=[('TB',3,'NYY',2,'F'),('CWS',1,'DET',4,'7'),('MIA',5,'WSH',3,'F'),('ATH',2,'SEA',6,'8'),('MIL',4,'PIT',1,'F'),('SD',7,'COL',5,'5'),('CLE',0,'KC',2,'6'),('PHI',3,'NYM',3,'9'),('TOR',2,'BAL',1,'F'),('HOU',5,'LAA',4,'7'),('ATL',6,'CIN',2,'F'),('CHC',3,'STL',1,'4'),('TEX',1,'MIN',0,'3')]
def oots(k,c,o,w,h):
    a=w/h;L=[q for q in OG if not {c,o}&{q[0],q[2]}];n=min(range(1,4),key=lambda r:abs(w/max(1,min(len(L)//r,round(a*r/1.9)))/(h/r)-1.9)) if a>1.2 else max(2,min(len(L),round(h/w*1.9)));m=max(1,min(len(L)//n,round(a*n/1.9)));cw,ch=w/m,h/n
    for i,(p,u,q,v,e) in enumerate(L[:n*m]):
        x,y=cw*(i%m),ch*(i//m);g=max(2,ch*.02);k.r(x+g,y+g,x+cw-g,y+ch-g,(0,0,0),.55);z=min(ch*.4,cw*.24)
        for j,(t,s) in enumerate(((p,u),(q,v))):yy=y+ch*(.27+.46*j);k.g(logo(t),x+cw*.04,yy-ch*.2,cw*.2,ch*.4);k.t(x+cw*.27,yy,t,z,W_,mw=cw*.3);k.t(x+cw*.72,yy,s,z*1.05,Y_,'r')
        k.t(x+cw*.87,y+ch*.5,e,z*.9,G_,'m')
def led(a,asp):
    """真的球場小板子是 LED 點陣：黑底、一顆一顆燈、只有發光的地方亮"""
    f=a[...,:3].astype('f4');h,w=f.shape[:2];lum=f.max(2,keepdims=True);f=f*np.clip((lum-70)/70,0,1)   # 底色變黑
    n=max(40,min(96,int(round(w/asp/9)))) ;m=int(round(n*asp));m=min(m,w//5);n=min(n,h//5) if h//5>=32 else n
    q=cv2.resize(f,(m,n),interpolation=cv2.INTER_AREA);q=np.clip(q*1.35,0,255);k=max(4,int(np.ceil(max(w/m,h/n))));y,x=np.mgrid[0:k,0:k]+.5;d=np.hypot(x-k/2,y-k/2)/(k/2);dot=np.clip((1.05-d)*2.2,.18,1)
    b=np.repeat(np.repeat(q,k,0),k,1)*np.tile(dot,(n,m))[...,None];glow=cv2.GaussianBlur(cv2.resize(q,(m*k,n*k),interpolation=cv2.INTER_LINEAR),(0,0),k*.6)*.25;b=cv2.resize((b+glow+5).clip(0,255),(w,h),interpolation=cv2.INTER_AREA);o=a.copy();o[...,:3]=b.astype('u1');return o
def make(c,asp,kind,col,n=0,W=1024,cap=1024):
    a=make0(c,asp,kind,col,n,W,cap);v=float(np.clip(asp,.3,26));return led(a,v) if kind in('oots','count','pit','bat','line') or kind=='auto' and v>4.2 else a
def make0(c,asp,kind,col,n=0,W=1024,cap=1024):
    """asp＝螢幕實際長寬比。先照實際比例排版，再縮成貼圖尺寸（寬 1024 或高 1024）"""
    asp=float(np.clip(asp,.3,26));tw,th=(W,int(np.clip(round(W/asp/64)*64,128,cap))) if asp>=1 else (max(256,int(round(cap*asp/64)*64)),cap)
    w,h=(int(max(tw,th*asp)),int(max(th,tw/asp)));w=int(h*asp);z=min(1.,2600/w);w,h=int(w*z),int(h*z);k=C(w,h,col(c)[0]);b=B(c,col);m=min(w,h)*.02
    if n:
        P=[q for q in sorted(b.H,key=lambda x:-float(x['stat']['ops'])) if photo(q['player']['lastName'],q['player']['firstName'])];b.star=P[n%len(P)] if P else b.star
    if kind=='auto':kind='line' if asp>8 else 'mid' if asp>4.2 else 'wide' if asp>2.6 else 'big' if asp>=1.3 else 'tall'
    if kind in('line','bat','pit') and asp<4.2 and kind!='bat':kind='mid2' if kind=='pit' else 'line'
    if kind=='count' and asp<8:kind='line'
    if kind=='count':b.count(k,w*.03,h*.15,w*.94,h*.7)
    elif kind=='line':
        if asp>14:   # 很長：左邊逐局、右邊好壞球
            b.line(k,0,0,w*.62,h);b.count(k,w*.65,h*.2,w*.33,h*.6)
        else:b.line(k,0,0,w,h)
    elif kind=='bat':
        q=b.star;S=q['stat'];lw=min(h*.95,w*.13);k.g(logo(c),m,h*.05,lw,h*.9);X=lw+3*m+w*.01;k.t(X,h*.3,'AT BAT   '+q['pos'],h*.28,G_,mw=w*.3);k.t(X,h*.67,b.nm(q),h*.52,W_,mw=w*.33)
        for i,(l,f) in enumerate((('AVG','avg'),('HR','homeRuns'),('RBI','rbi'),('OBP','obp'),('OPS','ops'))):cx=w*(.53+.1*i);k.t(cx,h*.26,l,h*.28,G_,'m',w*.09);k.t(cx,h*.67,S[f],h*.5,Y_ if l=='AVG' else W_,'m',w*.09)
    elif kind=='pit':b.pit(k,0,0,w,h)
    elif kind=='oots':oots(k,c,b.o,w,h)
    elif kind=='mid':   # 4~8：打者卡＋逐局
        q=h*2.1;b.bat(k,m,m,min(q,w*.42),h-2*m);x=min(q,w*.42)+3*m;b.line(k,x,m,w-x-m,h*.68);b.count(k,x,h*.76,w-x-m,h*.2)
    elif kind=='mid2':b.line(k,m,m,w-2*m,h*.45);b.pit(k,m,h*.5,w-2*m,h*.3);b.count(k,w*.03,h*.83,w*.94,h*.14)
    elif kind=='star':   # 副螢幕：主打者大頁
        b.bat(k,m,m,w-2*m,h*.72);b.line(k,m,h*.76,w-2*m,h*.23) if asp<2.2 else b.pit(k,m,h*.78,w-2*m,h*.2)
    elif kind=='wide':
        lw=min(w*.24,h*.95);b.lineup(k,m,m,lw,h-2*m,0);b.lineup(k,w-lw-m,m,lw,h-2*m,1);x=lw+2*m;v=w-2*lw-4*m;b.line(k,x,m,v,h*.28);b.bat(k,x,h*.32,v,h*.54);b.count(k,x,h*.88,v,h*.1)
    elif kind=='tall':
        k.g(logo(c),m,m,w*.16,h*.1);k.t(w*.58,h*.06,col(c,1),h*.08,W_,'m',w*.78);b.line(k,m,h*.12,w-2*m,h*.16);b.bat(k,m,h*.3,w-2*m,h*.27);b.lineup(k,m,h*.59,w*.49-m,h*.345,0);b.lineup(k,w*.51,h*.59,w*.49-m,h*.345,1);b.count(k,w*.03,h*.945,w*.94,h*.045)
    else:
        b.line(k,m,m,w-2*m,h*.2);b.lineup(k,m,h*.23,w*.24,h*.6,0);b.lineup(k,w*.76-m,h*.23,w*.24,h*.6,1);b.bat(k,w*.24+2*m,h*.23,w*.52-4*m,h*.6);b.pit(k,m,h*.85,w*.6,h*.14);b.count(k,w*.62,h*.86,w*.37,h*.12)
    a=np.array(k.im.resize((tw,th),Image.LANCZOS));return np.dstack([a,np.full(a.shape[:2],255,'u1')])

def bos_col(c,n=0):
    """芬威用的隊色（不可匯入 造球場：它會把骨架換成別座）"""
    if c=='BOS':return 'BOSTON RED SOX' if n else ((14,34,64),(189,48,57))
    return '' if n else ((12,35,64),(196,206,211))
