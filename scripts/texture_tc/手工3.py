"""手工圖第三批（1224d；在 手工2.py 之後跑），一律從原圖畫，字高不超過原字"""
import warnings;warnings.filterwarnings('ignore')
import pickle,numpy as np
from live import Live;from dec import decode;from eng import mk,stamp;from work import V
L=Live();W=[255,255,255]
def edit(pre,fn):
    m=next(q for q in V if q.startswith(pre));r=V[m];a=decode(L.read(r[0]),r).copy();fn(a);np.save(f'new/{m}.npy',a);print(pre,r[0])
def cell(a,box,t,st,h,f='黑',al='c',**k):
    x0,y0,x1,y1=box;a[y0:y1,x0:x1]=0;stamp(a,((x0+x1)/2 if al=='c' else x0+1,(y0+y1)/2),t,st,h,x1-x0-2,f,align=al,**k)
def arrow(a):
    for y0,y1,t,k in((8,94,'關鍵點',[((0,20,150),4),((0,75,215),4)]),(110,194,'進攻點',[((120,0,60),4),((175,10,95),4)]),(210,294,'防守點',[((0,85,45),4),((15,140,80),4)])):
        o=a[y0:y1].copy();l,r=o[:,60].astype(float),o[:,296].astype(float);body=(l[:,3]>200)&(r[:,3]>200);w=np.linspace(0,1,204)[:,None];ys=np.flatnonzero(body);b1=ys.max() if len(ys) else y1
        for i in range(y1-y0):
            c=l*0
            a[y0+i,92:296]=(l[i]*(1-w)+r[i]*w).round() if body[i] else (r[i] if i<b1 else l[i])
        yy=y0+(ys.min()+ys.max())/2 if len(ys) else (y0+y1)/2;stamp(a,(194,yy-5),t,mk(W,k),40,190,'黑',shear=.12)
edit('501663',arrow)
B=mk([[225,235,255],[190,200,255],[150,150,255]],[((40,60,200),3),((12,12,80),9)]);R=mk([[255,240,240],[255,200,200],[255,150,150]],[((150,25,50),3),((48,4,28),9)])
G=mk([[205,205,205],[185,185,185],[170,170,170]],[((60,60,60),3),((30,30,40),2)])
def sw(a):
    a[:]=0
    for y,b,t in((0,B,'快'),(128,R,'慢')):
        for x,p in((118,'太'),(374,'稍')):
            s2=(G[0],np.concatenate([G[1][:6],b[1][4:]]) if 0 else G[1],G[2]);o=(b[0],b[1],b[2])
            base=mk(list(np.array(b[1][6,0,:3])),[(list(np.array(b[1][6,0,:3])),9)]);stamp(a,(x,y+36),'揮棒',base,38,150,'黑',shear=.12);stamp(a,(x,y+86),p+t,o,46,170,'黑',shear=.12);stamp(a,(x,y+36),'揮棒',G,38,150,'黑',shear=.12)
edit('1361b6',sw)
K=[((0,0,0),4),((255,255,255),6)]
def rate(a):
    for y0,y1,cx,t,c,h in((0,72,158,'完美！！',[[255,150,45],[255,140,40],[255,45,15],[255,45,15]],40),(72,142,158,'太棒了！',[[255,230,0],[255,220,0],[255,165,0],[255,160,0]],38),(142,212,158,'不錯！',[[170,255,0],[160,255,0],[60,250,0],[50,245,0]],38),(212,288,158,'不佳',[[225,205,255],[215,190,255],[175,110,255],[165,100,250]],38)):
        a[y0:y1,0:320]=0;stamp(a,(cx,(y0+y1)/2),t,mk(c,K),h,280,'黑',shear=.12)
edit('a0c93f',rate)
Y=mk([[255,215,60],[255,250,20],[255,240,30],[255,190,45]],[])
def hl(a):
    p='new/'+next(q for q in V if q.startswith('a1b849'))+'.npy';n=np.load(p);a[:]=n;cell(a,(8,122,180,176),'精華',Y,33,shear=.12)
edit('a1b849',hl)
def fr(a):
    p='new/'+next(q for q in V if q.startswith('4c4066'))+'.npy';a[:]=np.load(p);cell(a,(130,145,760,250),'先馳得點重播',Y,72,shear=.12)
edit('4c4066',fr)

def call(t,top,bot,din,dout,sh,h=84,yc=None):
    """判定大字：字身漸層＋深色邊＋白邊＋右下陰影；整體不超出原字範圍"""
    def fn(a):
        al=a[...,3]>60;ys=np.flatnonzero(al.any(1));xs=np.flatnonzero(al.any(0));y0,y1,x0,x1=ys[0],ys[-1]+1,xs[0],xs[-1]+1;a[:]=0
        ring=[(din,5),(dout,3),((222,226,222),4)];w=12;cx,cy=(x0+x1)/2-2,(y0+y1)/2-3;mw=x1-x0-8;H=min(h,y1-y0-2*w-8)
        s2=np.zeros_like(a);stamp(s2,(cx+4,cy+7),t,mk([sh,sh],[(sh,w)]),H,mw,'黑',shear=.1);s2[...,3]=(s2[...,3]*.82).astype(np.uint8);a[:]=s2
        stamp(a,(cx,cy),t,mk([top,bot],ring),H,mw,'黑',shear=.1)
    return fn
BL=([55,215,255],[225,252,255],(30,60,205),(35,80,225),(40,95,215));YE=([255,192,0],[252,255,165],(125,92,0),(150,120,10),(120,118,95))
PK=([255,105,165],[255,228,255],(160,0,95),(235,40,155),(125,70,105));GR=([45,240,40],[225,255,195],(5,95,45),(25,150,95),(75,115,95))
for k,t,c in(('9a1158','暫停',BL),('6aa40a','壞球',BL),('428273','開始比賽',BL),('83981d','突破僵局',BL),('e69869','界外',YE),('9964ba','好球',YE),('493f4c','攻守交換',PK),('48aa44','出局',PK),('c0d35b','比賽結束',PK),('459743','界內',GR),('7f688e','四壞球',GR),('9ec105','觸身球',GR)):edit(k,call(t,*c))
def ban(t,y1,x1,c):
    def fn(a):
        a[0:y1,0:x1+8]=0;f,r,s=c;st=mk(f,[(r,7),((255,255,255),4)]);s2=np.zeros_like(a);w=11;cx,cy=(16+x1)/2-2,(y1+4)/2-4;stamp(s2,(cx+4,cy+7),t,mk([s,s],[(s,w)]),58,x1-20,'黑',shear=.08);s2[...,3]=(s2[...,3]*.85).astype(np.uint8);q=s2[:y1,:x1+8];a[:y1,:x1+8]=q
        stamp(a,(cx,cy),t,st,58,x1-20,'黑',shear=.08)
    return fn
NB=([[255,255,245],[255,250,215],[255,225,95]],(0,32,130),(45,65,135));RD=([[255,255,255],[255,235,230],[255,150,150]],(22,18,42),(75,65,90))
for k,t,x1,c in(('3ef4dc03','球探塔空中庭園',557,NB),('d04fde8b','球探島東海岸',494,NB),('3c49af3e','新頭目出現！？',641,NB)):edit(k,ban(t,104,x1,c))
RD2=([[255,255,255],[255,235,230],[255,150,150]],(22,18,42),(235,60,140))
def boss(a):
    a[0:104,0:760]=0;stamp(a,(378,52),'與認真的魔王最終決戰！！',mk(RD2[0],[(RD2[1],7),(RD2[2],4)]),58,722,'黑',shear=.08)
edit('00e0a8f4',boss)
def mis(a):
    a[50:114,336:700]=a[50:114,330:331];stamp(a,(517,82),'美崎的評價',mk(W,[]),50,340,'圓')
edit('14a8',mis)
