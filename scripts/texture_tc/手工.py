"""自動做不來的個別圖（在 build.py 之後跑）。目前：PEN_MAIN_MENU 的「スキップ」按鈕"""
import pickle,os,numpy as np
from live import Live;from dec import decode;from eng import mk,stamp;from PIL import Image
O=pickle.load(open('seg.pkl','rb'));tx={r[9]:r for r in pickle.load(open('tex.pkl','rb')) if len(r)>9};L=Live()
for m,gs in O.items():
    for x0,y0,x1,y1,h in gs:
        if h!='cb4346b1cee76530':continue
        r=tx[m];p=f'new/{m}.npy';a=np.load(p) if os.path.exists(p) else decode(L.read(r[0]),r).copy()
        X,Y=max(0,x0-1),max(0,y0-1);g=a[Y:y1+1,X:x1+1].astype(float)
        g[:35,110:]=0
        for x in range(110,290):
            k=(g[59,x,:3]+1)/(g[59,70,:3]+1);g[35:57,x]=g[35:57,70];g[39:57,x,:3]=(g[39:57,70,:3]*k).clip(0,255)
        a[Y:y1+1,X:x1+1]=g.astype(np.uint8)
        stamp(a,(X+225,Y+28),'跳過',mk([[255,255,255],[255,255,255],[205,205,210]],[((20,12,5),3)]),46,150,'黑',shear=.12)
        np.save(p,a);c=Image.fromarray(a[Y:y1+1,X:x1+1]);b=Image.new('RGBA',c.size,(235,235,235,255));b.alpha_composite(c);b.resize((c.width*2,c.height*2)).save('cmp/w.png');print(m,r[0],a.shape)

from PIL import ImageFilter
def hand(pre,box,text,style,h,alpha=False,blur=0,shear=0):
    """box 內以左右邊緣顏色內插抹掉（alpha=True 直接清成透明），再置中畫 text"""
    m=next(k for k in tx if k.startswith(pre));r=tx[m];p=f'new/{m}.npy';a=np.load(p) if os.path.exists(p) else decode(L.read(r[0]),r).copy();x0,y0,x1,y1=box
    if alpha:a[y0:y1,x0:x1]=0
    else:
        l=a[y0:y1,x0-3:x0].mean(1);q=a[y0:y1,x1:x1+3].mean(1);t=np.linspace(0,1,x1-x0)[None,:,None];a[y0:y1,x0:x1]=(l[:,None]*(1-t)+q[:,None]*t).round()
    b=a.copy() if not blur else np.zeros_like(a);stamp(b,((x0+x1)/2,(y0+y1)/2),text,style,h,x1-x0,'圓' if alpha else '黑',shear=shear)
    if blur:
        B=np.array(Image.fromarray(b).filter(ImageFilter.GaussianBlur(blur))).astype(float);A=B[...,3:]/255;a[...,:3]=(a[...,:3]*(1-A)+np.array(style[0][0][:3])*A).round()
    else:a=b
    np.save(p,a);print(pre,r[0],a.shape)
if __name__=='__main__':
    hand('ddac1c83',(890,373,985,406),'陰天',mk([235,210,175],[]),27,alpha=True)
    hand('37f371e5',(838,134,974,166),'最高分',mk([125,145,85],[]),24,blur=1.6)
    CARD={'b3cc00b58757e3c6':[(205,130,220),(120,40,150)],'f7449ff018b92e2a':[(120,200,100),(35,120,30)],'72513d475e9ab4ae':[(225,120,160),(150,30,80)]}
    for m,gs in O.items():
        for g in gs:
            if g[4] in CARD:f,k=CARD[g[4]];X,Y=int(g[0]),int(g[1]);print(X,Y);hand(m,(X+17,Y+25,X+103,Y+49),'開放卡',mk([255,235,250],[(k,2)]),17)
    st=mk([255,255,255],[((150,15,30),4),((18,34,78),9)]);s2=mk([255,255,255],[((150,15,30),3),((18,34,78),5)])
    import json,re
    for y in json.load(open('cmp/AC.json')):
        if y[2]=='オンライン予選':
            k=y[1].split('@')[0];m=[q for q in tx if q.startswith(k)][0];r=tx[m];a=decode(L.read(r[0]),r).copy();S=a.shape[1]/640
            z=[q[3] for q in json.load(open('cmp/AC.json')) if q[1].startswith(k) and '大' in q[2]];print(k,r[0],a.shape,z)
            if not z:continue
            q=a[int(40*S):int(128*S),int(247*S):int(472*S)];q[q[...,0]>45,:3]=(18,34,78)
            stamp(a,(358*S,68*S),z[0],st,42*S,250*S,'黑',shear=.15);stamp(a,(354*S,113*S),'線上預賽',s2,25*S,190*S,'黑',shear=.15);np.save(f'new/{m}.npy',a)
    from PIL import ImageFilter as F
    m=next(q for q in tx if q.startswith('4edf355c'));r=tx[m];a=decode(L.read(r[0]),r).copy()
    al=np.array(Image.fromarray(a[...,3]).filter(F.MinFilter(13)));q=np.zeros(al.shape,bool);q[368:436,58:454]=True
    q&=(al>200)&(a[...,0]>20);a[q,:3]=(0,33,87);stamp(a,(256,404),'線上預賽',mk([255,255,255],[]),54,340,'黑',shear=.12);np.save(f'new/{m}.npy',a);print('4edf')
    # 數字字型條：只換「万円」「試合まで」，數字位置不能動
    def cell(a,box,t,st,h,f='黑'):
        x0,y0,x1,y1=box;a[y0:y1,x0:x1]=0;stamp(a,((x0+x1)/2,(y0+y1)/2),t,st,h,x1-x0,f)
    def edit(pre,fn):
        m=next(q for q in tx if q.startswith(pre));r=tx[m];p=f'new/{m}.npy';a=np.load(p) if os.path.exists(p) and pre in('a6e13e3a','2ccc75b9') else decode(L.read(r[0]),r).copy();fn(a);np.save(p,a);print(pre,r[0])
    G=[[255,253,235],[255,248,220],[255,222,160],[255,252,235]]
    for pre,k in [('f15e4d2e',(105,45,45)),('0bb36aee',(30,38,110)),('a4272e80',(25,30,90))]:
        def fn(a,k=k):cell(a,(492,8,540,60),'萬',mk(G,[(k,4)]),36);cell(a,(545,8,592,60),'圓',mk(G,[(k,4)]),36)
        edit(pre,fn)
    edit('a6e13e3a',lambda a:cell(a,(104,150,216,193),'距比賽',mk([255,255,255],[((30,135,255),4)]),27,'圓'))
    edit('e98f7ba8',lambda a:(cell(a,(208,66,254,125),'萬',mk([0,0,0],[]),46),cell(a,(255,66,302,125),'圓',mk([0,0,0],[]),46)))
    edit('2ccc75b9',lambda a:cell(a,(2,5,1536,255),'恭喜進入職棒！',mk([[255,250,60],[255,225,20],[255,150,10],[225,80,0]],[((150,15,25),6),((25,30,100),6)]),175))
    def fn(a):
        a[80:304,103:393]=0
        for y,t,c in [(108,'排除麻煩',(38,44,110)),(163,'強化設備',(122,8,205)),(219,'強化醫療',(8,135,20)),(274,'學長的應援',(240,108,35))]:
            for dx,k in ((2,(25,28,50)),(0,c)):stamp(a,(106+dx,y+dx),t,mk(list(k),[]),44,290,'圓',align='l')
    edit('08b66620',fn)
    def fn(a):cell(a,(4,2,176,42),'重播',mk([255,255,255],[]),34,'圓')
    edit('1e409b5c',fn)
