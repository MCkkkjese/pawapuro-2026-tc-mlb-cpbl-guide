"""手工圖第四批（1224d；最後跑）：字蓋在牌子／膠囊上的格子。牌子用原圖補回來再上字，其他格子沿用 new/"""
import warnings;warnings.filterwarnings('ignore')
import json,glob,cv2,numpy as np
from live import Live;from dec import decode;from eng import mk,stamp;from work import V
L=Live();W=[255,255,255];DM=[json.loads(l) for p in glob.glob('dmg/*.jsonl') for l in open(p)]
def edit(pre,*fs):
    for m in [k for k in V if k.startswith(pre)]:
        r=V[m];o=decode(L.read(r[0]),r)
        try:a=np.load(f'new/{m}.npy')
        except FileNotFoundError:a=o.copy()
        for f in fs:f(a,o)
        np.save(f'new/{m}.npy',a)
def back(b):
    x0,y0,x1,y1=b
    return lambda a,o:a.__setitem__((slice(y0,y1),slice(x0,x1)),o[y0:y1,x0:x1])
def row(a,o,b):
    """每一列用左右兩側的顏色內插補滿（牌子橫向一致時用）"""
    x0,y0,x1,y1=b;p=lambda c:np.concatenate([c[...,:3]*c[...,3:]/255,c[...,3:]],-1)
    l,r=p(o[y0:y1,x0-2:x0].astype(float)).mean(1),p(o[y0:y1,x1:x1+2].astype(float)).mean(1);t=np.linspace(0,1,x1-x0)[None,:,None];z=l[:,None]*(1-t)+r[:,None]*t;al=z[...,3:];z[...,:3]=np.where(al>0,z[...,:3]*255/np.maximum(al,1),0);a[y0:y1,x0:x1]=z.clip(0,255).round()
def plate(b,t,st,h,c=None,f='黑',sh=.1,mw=None):
    def fn(a,o):
        x0,y0,x1,y1=b;row(a,o,b);stamp(a,c or ((x0+x1)/2,(y0+y1)/2),t,st,h,mw or x1-x0,f,shear=sh)
    return fn
def inp(b,t,st,h,tol=28,f='黑',sh=.1,bg=None,g=3,c=None):
    """平底色的牌子：跟底色不同的地方（字）補成底色"""
    def fn(a,o):
        x0,y0,x1,y1=b;q=o[y0:y1,x0:x1].copy();s=q[...,:3].astype(float);k=np.array(bg if bg else np.median(np.concatenate([s[:2].reshape(-1,3),s[-2:].reshape(-1,3)]),0));m=(np.abs(s-k).max(2)>tol)&(q[...,3]>100);m=cv2.dilate(m.astype(np.uint8),np.ones((g,g),np.uint8))
        q[...,:3]=np.where(m[...,None]>0,k.astype(np.uint8),q[...,:3]);a[y0:y1,x0:x1]=q;stamp(a,c or ((x0+x1)/2,(y0+y1)/2),t,st,h,x1-x0-6,f,shear=sh)
    return fn
# 1 季賽主選單的斜角橫幅
BT=mk([W,W,[205,205,208]],[((40,18,8),4)])
for m,r in V.items():
    if r[0]!='PEN_MAIN_MENU.CHK':continue
    q=[d for d in DM if d[3]==m and d[4][0]==0 and d[4][1] in(7,13,14) and d[4][2]>300]
    if not q:continue
    t=q[0][5];big=q[0][4][1]==7;w=327 if big else 303
    def ban(a,o):
        a[:]=o;yy=np.flatnonzero(o[:,45,3]>230);y0,y1=yy[0],yy[-1]+1;c=o[:,45].copy();a[:,45:]=0;a[:,45:w-45]=c[:,None]
        lf=o[y0:y1,:45][::-1,::-1];dk=(lf[...,:3].max(2)<70)|(lf[...,3]<200);rr=np.repeat(o[y0:y1,45:46],45,1);a[y0:y1,w-45:w]=np.where(dk[...,None],lf,rr)
        stamp(a,(208,42 if big else 40),t,BT,40,182,'黑',shear=.08)
    edit(m,ban)
# 2 成功模式行動按鈕：三組（亮、選取、灰）× 三欄 × 三列，格線固定
BR=(62,24,6)
def grid(a,o):
    a[:]=o
    for g,(f,k) in enumerate((([[255,255,250],[255,235,150],[255,185,20]],BR),([[255,255,250],[255,248,215],[255,238,165]],BR),([W,W,W],(45,45,45)))):
        st=mk(f,[(k,4)])
        for r,c,x0,x1,t in((0,0,97,291,'向總教練展現'),(0,1,429,622,'向教練展現'),(0,2,764,955,'向隊友展現'),(1,0,120,184,'休息'),(1,2,786,855,'遊玩'),(2,0,107,192,'約會'),(2,2,784,853,'裝備')):
            y=45+g*282+r*94;q=o[y-6:y+46,x0-3:x1+3]
            for v in range(y-6,y+46):
                wh=(o[v,x0-4:x1+4,:3].min(1)>235).sum();ins=y+1<=v<=y+37
                if ins:a[v,x0-3:x1+3]=(255,255,255,255) if t!='約會' or True else a[v,x0-3:x1+3]
                else:a[v,x0-3:x1+3]=o[v,(300 if r==0 else 200)+(0,333,668)[c]-(0 if r==0 else 4)]
            if c==1:a[y-6:y+46,623:662]=o[y-6:y+46,290:329]
            stamp(a,((x0+x1)/2,y+19.5),t,st,29,x1-x0+(0 if r==0 else 14),'黑',shear=.04)
for m,r in V.items():
    if r[0]=='SCS_MAIN_S2.CHK' and tuple(r[2:4])==(1024,1024) and any(d[3]==m and d[5]=='向教練展現' for d in DM):edit(m,grid)
# 3 道具名與戀愛紀錄標題
HR=mk([[255,245,0],[255,215,10],[255,140,25]],[((150,12,6),4),((255,255,255),3)])
for k in '4a63f5 695326 6fc235 aca737 b63b11 bee4fe c1465e f3e204'.split():
    d=next(d for d in DM if d[3].startswith(k))
    def hr(a,o):x0,y0,x1,y1=[int(v) for v in d[4]];a[:y1+4,:x1+6]=0;stamp(a,((x0+x1)/2,(y0+y1)/2),d[5],HR,52,x1-x0-4,'黑',shear=.12)
    edit(k,hr)
LF=mk([[255,225,70],[255,165,30],[255,95,10]],[((185,8,16),7),((255,255,255),7)])
for k in '424662 c2a2f2 d772df'.split():
    d=next(d for d in DM if d[3].startswith(k))
    def lf(a,o):x0,y0,x1,y1=[int(v) for v in d[4]];a[:y1+8,max(0,x0-8):x1+8]=0;stamp(a,((x0+x1)/2,(y0+y1)/2),d[5],LF,68,x1-x0-4,'黑')
    edit(k,lf)
# 4 1P～4P 操作選項
G4=mk([[185,255,205],[165,255,185]],[((12,50,90),4)])
def p4(a,o):
    a[:]=o
    for y in(29,88,148,208):a[y-28:y+29,89:320]=0;stamp(a,(92,y),'操作選項',G4,38,215,'圓',align='l')
edit('91b27a',p4);edit('23399c',p4)
# 5 零星
BP=mk([W,W],[((62,140,235),4)])
edit('4920a2',plate((72,0,157,64),'休息',BP,31,(114,28)));edit('edee60',plate((60,0,166,64),'約會',BP,31,(112,28)));edit('da8c31',plate((54,0,177,64),'資料',BP,31,(114,28)))
edit('237c6b',plate((186,572,492,620),'攜帶道具',mk([W],[]),30,f='圓',sh=0))
b7=next(d for d in DM if d[3].startswith('7d384a') and d[5].startswith('成功'))[4];edit('7d384a',plate((int(b7[0])-4,int(b7[1])-3,int(b7[2])+6,int(b7[3])+4),'成功模式攜帶道具',mk([W],[]),29,sh=0))
edit('4e68e1',back((596,580,800,672)),inp((622,604,772,650),'說明',mk([W,[255,250,225]],[]),36,bg=(18,32,72),tol=16),back((600,722,800,818)),inp((626,742,770,790),'說明',mk([W,[200,235,255]],[]),34,bg=(18,32,72),tol=16))
edit('af7976',back((515,378,730,452)),inp((534,389,713,442),'超同步',mk([W],[]),40,sh=.15),back((716,378,900,452)),inp((734,389,884,442),'暴腦',mk([W],[]),40,sh=.15))
edit('d4fe60',back((340,370,512,455)),back((0,340,256,408)),inp((30,356,200,392),'偷懶癖',mk([W],[((80,62,10),3)]),27,sh=.1))
edit('2fe4c8',back((150,48,246,102)),inp((158,58,238,92),'用餐',mk([W],[]),25,sh=0))
edit('659262',back((425,150,1024,250)));edit('1f11a8',back((290,284,420,366)))
edit('bf6e94',back((300,140,430,212)))
'''略：ATL_TOP 的緞帶三條維持日文'''
edit('0cccca',back((0,0,1024,520)))
def cells_(ls):
    def fn(a,o):
        for (x0,y0,x1,y1),t,st,h in ls:a[y0:y1,x0:x1]=0;stamp(a,((x0+x1)/2,(y0+y1)/2),t,st,h,x1-x0-6,'圓')
    return fn
edit('3357e7',cells_([((0,322,190,380),'實況地圖',mk([W,W],[((225,140,10),6)]),38),((192,322,384,380),'實況地圖',mk([W,W],[((85,185,30),6)]),38)]))
edit('f04f05',cells_([((0,1026,390,1154),'參加冬季聯盟',mk([[255,170,70],[250,125,30],[235,85,5]],[((75,28,5),8)]),86),((394,1026,788,1154),'參加冬季聯盟',mk([[165,165,165],[135,135,135],[105,105,105]],[((45,45,45),8)]),86)]))
# 比賽中的先發／後援小牌（紅色底牌保留）、選單的比分
def sp(a,o):
    a[0:66,0:130]=o[0:66,0:130]
    for x0,x1,xs,t in((8,58,6,'先發'),(73,124,71,'後援')):
        row(a,o,(x0,11,x1,60));stamp(a,((x0+x1)/2,35.5),t,mk([W,W],[((168,72,70),4)]),38,x1-x0-4,'圓')
edit('b13003',sp)
def sc(a,o):a[0:46,0:176]=0;stamp(a,(88,22),'比分',mk([W,W],[]),34,120,'圓')
edit('dfe218',sc)
