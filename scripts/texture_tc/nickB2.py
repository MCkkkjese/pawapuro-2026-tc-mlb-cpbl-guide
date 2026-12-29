from nickB import *
Y=(255,235,40);O_=(255,150,0)
ST={'黃紅':mk([(255,240,60),(255,225,0),(255,160,0)],[((200,20,0),3),((120,0,0),4)]),
 '藍描':mk([(255,225,60),(255,245,180)],[((20,50,120),3),((255,255,255),4)]),
 '綠':mk([(190,235,60),(100,185,20)],[((20,90,20),2),((255,255,255),4),((50,130,40),3)]),
 '藍':mk([(0,110,255),(0,60,235)],[((170,210,255),4),((70,130,230),2)]),
 '紅白':mk([(225,30,30),(240,130,60),(255,240,215)],[((255,255,255),2),((130,20,20),2),((255,255,255),3)]),
 '金':mk([(255,235,70),(235,160,40),(255,225,90)],[((110,65,0),6)]),
 '銀':mk([(245,245,250),(150,150,155),(250,250,250)],[((70,45,5),6)])}
def blk(a,b,h,x0,x1,name,st,rest=True):pass
SEG={}
def cup(base,name,st):
    for i in range(5):SEG[base+i]=[(10,402,[(name+'盃',st,402-10,(206,46),56)])]
def cup2(base,name,st):
    for i in range(5):SEG[base+i]=[(10,406,[(name,st,225,(118,46),50),('達人盃','金',180,(318,46),54)])]
cup(277,'實況野球','黃紅');cup(282,'明星賽','藍描');cup(287,'成功模式','綠');cup(292,'成功ＳＰ','藍');cup(364,'我的球隊','紅白')
cup2(297,'實況野球','黃紅');cup2(302,'明星賽','藍描');cup2(307,'成功模式','綠');cup2(312,'成功ＳＰ','藍');cup2(369,'我的球隊','紅白')
def auto(D):   # 學原字樣式的分段：(x0,x1,字)
    return D
AU={}
for b,c in((320,'大阪大賽'),(323,'札幌大賽'),(326,'福岡大賽'),(329,'東京大賽'),(332,'全國大賽')):
    for i in range(3 if b<332 else 5):
        n=b+i;AU[n]=[(122,398,c)]
AU[332]=[(114,336,'全國大賽'),(350,560,'真正王者')];AU[337]=[(122,398,'東京大賽'),(402,656,'挑戰者')];AU[336].append((402,656,'決賽選手'))
for n in(322,325,328,331,334):AU[n].append((412,626,'4強'))
AU[335].append((412,626,'8強'))
TM=['巨人隊','阪神虎隊','廣島鯉魚隊','養樂多燕子','橫濱灣星隊','中日龍隊','西武獅隊','火腿鬥士隊','歐力士猛牛','樂天金鷲隊','羅德海洋隊','軟銀鷹隊']
SP=[480,456,424,455,476,480,478,486,480,456,470,440]
AU[386]=[(196,358,'大賽')];AU[400]=AU[401]=AU[402]=[(44,452,'職業聯賽排名')]
AU[409]=[(98,570,'進攻的紅隊')];AU[410]=[(90,574,'防守的藍隊')]
RECT=set(SEG)
def rowfill(f,x0,x1,y0=2,y1=90):
    g=f.astype(np.float32);l=g[y0:y1,max(0,x0-5):x0-1].mean(1);r=g[y0:y1,x1+1:x1+5].mean(1);t=np.linspace(0,1,x1-x0)[None,:,None];g[y0:y1,x0:x1]=l[:,None]*(1-t)+r[:,None]*t;return g.round().astype(np.uint8)
F=None
def loadF():
    global F
    if F is None:F=np.stack([join(np.array(S[i])) for i in range(418)])
    return F
MB={353:(105,560),389:(90,575),396:(36,622),411:(85,580),412:(90,575),413:(95,565),418:(95,565),416:(90,575),417:(90,575),319:(16,646)}
def masks(n):
    """各稱號的文字區 [(x0,x1)]"""
    if n in SEG:return [(s[0],s[1]) for s in SEG[n]]+[(446,602)]
    if n in AU:return [(s[0]-6,s[1]+6) for s in AU[n]]+([(0,400)] if 320<=n<=337 else [])
    if n in MB:return [MB[n]]
    x=[t for t in OB[V[f'CSNB{n:03}.CHK'][9]] if t[3]<60];x0=min(max(14,min([t[2] for t in x] or [180])),268);x0=int(x0);return [(x0-10,672-x0)]
def plate(n,rects,soft):
    """同底圖的其他稱號互補出乾淨底；剩下的左右內插（soft=False 時交給 inpaint）"""
    F=loadF();f=F[n-1];M=np.zeros(f.shape[:2],bool)
    for a,b in rects:M[2:90,max(0,a):b]=1
    al=(f[...,3]>60);own=np.zeros_like(M)
    for a,b in masks(n):own[:,max(0,a):b]=1
    out=f.copy();need=M.copy()
    for j in np.argsort(np.abs(np.arange(1,419)-n)):
        j=int(j)
        if j==n-1 or not need.any():continue
        mj=np.zeros_like(M)
        for a,b in masks(j+1):mj[:,max(0,a):b]=1
        k=~own&~mj
        if k.sum()<2500:continue
        d=np.abs(F[j].astype(int)-f)[k]
        if d.mean()>2.5:continue
        t=need&~mj;out[t]=F[j][t];need&=mj
    if need.any() and soft:
        xs=np.where(need.any(0))[0]
        for s in np.split(xs,np.where(np.diff(xs)>1)[0]+1):
            a,b=s[0],s[-1]+1
            if a>5 and b<656:out=rowfill(out,a,b,2,90)
    return out,need
def redcol(f,a,b):
    q=f[24:68,a:b,:3].astype(int);d=np.abs(q-np.array([120,8,10])).sum(2).mean(0);i=int(d.argmin());return a+i,d[i]
RC={}
def redfill(g,n,a,b,don=None):
    f=loadF()[(don or n)-1];x,_=redcol(f,12,650 if don is None else 60);g[4:88,a:b]=f[4:88,x:x+1]
def unred(g,a,b):
    c=g[:,a:b].astype(int);r=(c[...,0]>150)&(c[...,1]<75)&(c[...,2]<75);r=cv2.erode(r.astype(np.uint8),np.ones((3,3)))>0
    for y in range(14,78):
        if r[y].sum()>2:
            m=np.median(c[y][r[y]],0);g[y,a:b][~r[y]]=m
def one2(n):
    f=loadF()[n-1];g=f.copy()
    if n in SEG:
        for a,b,ts in SEG[n]:
            
            m=[282,283,284]
            if (n-277)%5<3 and n<320 or n in(364,365,366,369,370,371):
                k=(n-277)%5 if n<320 else (n-364)%5;redfill(g,n,26 if n>=297 and n<364 or n>=369 else 30,b,m[k] if k<3 else None)
                if n>=297 and n<364 or n>=369:g[4:88,8:26]=np.where((g[4:88,8:26,3:]>90)&True,g[4:88,26:27],g[4:88,8:26])
            else:p,_=plate(n,[(a,b)],True);g[2:90,a:b]=p[2:90,a:b]
            for t,st,mw,c,h in ts:stamp(g,c,t.replace('ＳＰ','SP'),ST[st],h,mw,weight=.0)
    else:
        if n in range(374,386):seg=[(198,SP[n-374]-4,TM[n-374])]
        else:seg=AU[n]
        for a,b,t in seg:
            if t in('4強','8強'):
                c=g[:,404:572].astype(int);R=(c[...,0]>150)&(c[...,1]<80)&(c[...,2]<80);R=cv2.erode(R.astype(np.uint8),np.ones((3,3)))>0;gr=(c[...,1]>c[...,0]+25)&(np.arange(404,572)[None]<440);yy,xx=np.mgrid[0:92,404:572];el=((xx-519)/118.)**2+((yy-50)/40.)**2<1
                R0=np.median(c[R],0) if R.any() else np.array([200,30,25,255]);t_=el&~gr&(xx<566);g[:,404:572][t_]=R0;stamp(g,(498,48),'前',ST['銀'],60,120);continue
            replace(g,(a,8,b,84),t,font_='黑',pol='亮',h=54,w=7,trans=False,pad=5,maxw=b-a,center=((a+b)/2,46))
    np.save(f'out/CSNB{n:03}.npy',split(g,np.array(S[n-1])));return n,np.hstack([flat(f),flat(g)])
def one3(n):
    f=loadF()[n-1];r=masks(n)
    if 387<=n<=392:
        g=f.copy();redfill(g,n,*{387:(150,512),388:(170,490),389:(120,545),390:(150,512),391:(92,570),392:(120,545)}[n]);stamp(g,(331,46),T[n],ST['金'],60,370);np.save(f'out/CSNB{n:03}.npy',split(g,np.array(S[n-1])));return n,np.hstack([flat(f),flat(g)])
    p,need=plate(n,r,False);g=f.copy();a,b=r[0]
    k=dict(font_='黑',pol='亮',h=62,center=(331,46),maxw=min(600,max(b-a+30,360)),trans=False,pad=8,w=8)
    if n in STY:
        y=loadF()[STY[n]-1].copy();q=masks(STY[n])[0];replace(y,(q[0]+4,8,q[1]-4,84),'國',**k);k['style']=replace.last
    ok=replace(g,(a+4,8,b-4,84),'',**{**k,'maxw':None,'erase':13});st=k.get('style') or replace.last
    if need.mean()<.02:g=p
    elif np.abs(f[16:76,max(0,a-14):a-2,:3].astype(int).mean(1)-f[16:76,b+2:b+14,:3].astype(int).mean(1)).mean()<14 and f[16:76,max(0,a-14):a-2,:3].astype(int).std(1).mean()<9:g=rowfill(p,a,b)
    else:
        t=(~need)&(np.abs(p.astype(int)-f).sum(2)>0);g[t]=p[t]
    stamp(g,(331,46),T[n],st,62,k['maxw'],weight=.0)
    np.save(f'out/CSNB{n:03}.npy',split(g,np.array(S[n-1])));return n,np.hstack([flat(f),flat(g)])
STY={200:195,195:198,115:92}
if __name__=='__main__':
    Z='/Volumes/威中Mac/實況野球2026/工作區/';loadF()
    A1=sorted(set(SEG)|set(AU)|set(range(374,386)));bl=[n for n in range(1,419) if np.abs(F[n-1][40:60,20:44].astype(int)-blue[40:60,20:44]).mean()<4]
    A2=[n for n in range(1,419) if n not in A1 and n not in bl];a=[int(x) for x in sys.argv[1:]]
    if a:A1=[n for n in a if n in A1];A2=[n for n in a if n in A2]
    with __import__('multiprocessing').get_context('fork').Pool(8) as p:R1=p.map(one2,A1);R2=p.map(one3,A2)
    for nm,R,c in(('w1',R1,2),('w2',R2,4)):
        if not R:continue
        im=[r[1] for r in R];im+=[np.zeros_like(im[0])]*(-len(im)%c);q=np.vstack([np.hstack(im[i:i+c]) for i in range(0,len(im),c)]);Image.fromarray(q).resize((1560,q.shape[0]*1560//q.shape[1]),1).save(Z+nm+'.png')
