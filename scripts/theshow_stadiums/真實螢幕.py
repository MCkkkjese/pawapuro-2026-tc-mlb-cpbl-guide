"""真實大螢幕照片（大螢幕照片/原圖，來源見 來源.txt，只供自己的 mod 使用）→ 拉正、配合螢幕實際長寬比的貼圖。
pic(c,asp,kind) → RGBA 或 None（None＝這種板子沒有真實照片，照舊用 大螢幕.py）"""
import os,cv2,numpy as np,functools
H=os.path.dirname(os.path.abspath(__file__))+'/大螢幕照片/'
# 裁切框（470x360 縮圖座標）與四角（放大框內座標：左上 右上 右下 左下）
B=dict(BOS_3=(0,0,470,310),NYM_3=(0,0,470,352),SD_3=(0,0,270,360),ARZ_1=(0,60,470,300),ATL_1=(50,18,315,190),BAL_3=(0,0,470,352),CHC_1=(120,35,400,212),CIN_1=(55,60,420,155),CLE_1=(8,90,460,250),COL_1=(105,100,360,230),DET_1=(118,90,328,250),HOU_1=(110,108,385,250),KC_1=(20,112,218,340),LAA_1=(30,140,250,268),LAD_1=(50,85,428,240),MIL_1=(88,35,405,200),MIN_3=(0,0,470,314),NYY_1=(78,55,466,298),PHI_1=(48,132,360,315),PIT_1=(130,105,375,220),SEA_2=(0,105,270,258),SF_1=(0,0,470,352),STL_1=(42,108,434,325),TEX_1=(15,35,470,250),TOR_2=(136,112,390,225))
Q=dict(BOS=('BOS_3',84,98,577,130,582,340,84,328),NYM=('NYM_3',44,141,290,137,291,268,44,272),SD=('SD_3',16,170,277,170,277,306,16,310),ARZ=('ARZ_1',14,12,600,92,607,308,8,268),ATL=('ATL_1',38,22,594,92,594,375,16,335),
 BAL=('BAL_3',123.4,82.1,420.2,74.5,420.2,248.8,123.4,249.6),CHC=('CHC_1',42,22,584,110,588,368,36,328),CIN=('CIN_1',217,20,603,13,605,145,217,147),CLE=('CLE_1',28,25,594,30,590,200,30,196),COL=('COL_1',20,30,618,38,618,290,20,288),
 DET=('DET_1',22,58,560,40,560,238,22,242),HOU=('HOU_1',20,28,590,48,597,305,24,298),KC=('KC_1',27,22,343,15,352,385,28,395),LAA=('LAA_1',36,28,607,28,598,325,32,320),LAD=('LAD_1',18,14,600,14,600,200,18,200),
 MIL=('MIL_1',28,52,548,20,548,293,24,288),MIN=('MIN_3',21.7,70.4,263.5,108.1,263.5,176.3,17.3,147.9),NYY=('NYY_1',18,20,574,32,574,386,8,352),PHI=('PHI_1',20,70,606,55,612,290,20,293),PIT=('PIT_1',33,30,588,22,590,262,33,266),
 SEA=('SEA_2',40,20,620,12,620,330,40,312),SF=('SF_1',78,235,484,231,484,380,75,382),STL=('STL_1',18,15,608,18,606,335,15,310),TEX=('TEX_1',14,18,620,10,620,282,14,278),TOR=('TOR_2',66,42,572,42,578,238,60,240))
# 逐局比分那一條
S=dict(ARZ=('ARZ_1',10,216,606,258,607,308,8,268),LAA=('LAA_1',36,264,600,268,598,325,32,320),NYY=('NYY_1',10,290,574,310,574,386,8,352),SEA=('SEA_2',115,264,480,268,480,322,115,314),TOR=('TOR_2',62,197,578,200,578,238,60,240),MIL=('MIL_1',26,240,385,243,385,290,24,288),
 HOU=('HOU_1',22,262,590,266,597,305,24,298),COL=('COL_1',185,238,498,240,498,290,185,288),CIN=('CIN_1',217,116,512,114,512,145,217,147),PIT=('PIT_1',33,186,588,184,588,234,33,236),TEX=('TEX_1',14,208,620,208,620,282,14,278),ATL=('ATL_1',52,281,558,331,556,355,50,317))
@functools.lru_cache(8)
def _im(f):return cv2.imdecode(np.fromfile(H+'原圖/'+f,'u1'),1)
def warp(r):
    f,*q=r;m=_im(f);h,w=m.shape[:2];s=min(470/w,360/h);x0,y0,x1,y1=B[f];z=min(620/(x1-x0),420/(y1-y0));p=((np.array(q,float).reshape(4,2)/z+[x0,y0])/s).astype('f4')
    l=lambda a,b:float(np.linalg.norm(p[a]-p[b]));W,T=max(l(0,1),l(3,2)),max(l(0,3),l(1,2));W,T=int(W),int(T)
    o=cv2.warpPerspective(m,cv2.getPerspectiveTransform(p,np.array([[0,0],[W,0],[W,T],[0,T]],'f4')),(W,T),flags=cv2.INTER_AREA if W>1400 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    if f=='NYY_1':o=cv2.GaussianBlur(cv2.medianBlur(o,7),(0,0),2.4)   # 去掉翻拍螢幕的格紋
    if f=='BAL_3':   # 去翻拍橫紋：每一列的紅底、白字各自拉回整張的中位色
        o=o.astype('f4');wt=np.clip((o[...,0]-110)/70,0,1);rd=np.clip((o[...,2]-o[...,0]-15)/25,0,1)*(1-wt)*((np.arange(o.shape[1])[None]<o.shape[1]*.862)|(np.arange(o.shape[0])[:,None]<o.shape[0]*.37))
        for k in(wt,rd):
            m=k>.8;M=np.median(o[m],0);d=np.zeros((o.shape[0],3),'f4');ok=m.sum(1)>40
            for y in np.where(ok)[0]:d[y]=M-np.median(o[y][m[y]],0)
            o+=d[:,None]*k[...,None]
        m=(rd>.8)&(np.abs(o-np.median(o[rd>.8],0)).max(2)>14);o[m]=o[m]*.25+np.median(o[rd>.8],0)*.75   # 紅底殘紋壓平
        o=np.clip(o,0,255).astype('u1')
    if W<1000:   # 小照片：Mac 內建超解析放大 2 倍
        import 超解析;o=超解析.up(np.ascontiguousarray(np.dstack([o,np.full(o.shape[:2],255,'u1')])),2)[...,:3]
    o=o.astype('f4')
    lo,hi=np.percentile(o.max(2),(1,99.3));return np.clip((o-lo*.8)*min(1.9,250/max(hi-lo*.8,1)),0,255).astype('u1')   # 螢幕會發光：把亮部拉滿，不改內容
MX=1.35   # 最多拉伸
def pic(c,asp,kind='auto',W=1024,cap=1024):
    if kind in('oots','count','pit','bat') or c not in Q:return None
    a=None
    if kind=='line' or asp>7:
        if c not in S:return None
        a=warp(S[c])
    else:a=warp(Q[c])
    h,w=a.shape[:2];r=w/h
    if asp>r*MX:n=max(1,int(round(asp/r)));g=max(2,h//60);a=np.hstack(sum([[a,np.zeros((h,g,3),'u1')] for _ in range(n)],[])[:-1])   # 很長的螢幕：同一個轉播畫面並排
    elif asp<r/MX:v=int(h*asp*MX);x=(w-v)//2;a=a[:,x:x+v]
    tw,th=(W,int(np.clip(round(W/asp/64)*64,128,cap))) if asp>=1 else (max(256,int(round(cap*asp/64)*64)),cap)
    a=cv2.resize(a,(tw,th),interpolation=cv2.INTER_AREA if a.shape[1]>tw else cv2.INTER_CUBIC);return np.dstack([a[...,::-1],np.full((th,tw),255,'u1')])
if __name__=='__main__':
    import sys;o=[]
    for c in Q:
        a=warp(Q[c]);print(c,a.shape[1],'x',a.shape[0],round(a.shape[1]/a.shape[0],2),end=' | ');k=np.zeros((330,460,3),'u1');z=min(460/a.shape[1],280/a.shape[0]);b=cv2.resize(a,None,fx=z,fy=z,interpolation=3);k[:b.shape[0],:b.shape[1]]=b
        if c in S:b=warp(S[c]);z=min(460/b.shape[1],48/b.shape[0]);b=cv2.resize(b,None,fx=z,fy=z,interpolation=3);k[282:282+b.shape[0],:b.shape[1]]=b
        cv2.putText(k,c,(390,270),0,.9,(0,255,0),2);o.append(k)
    cv2.imwrite(sys.argv[1],np.vstack([np.hstack(o[i:i+5]) for i in range(0,25,5)]),[1,90])
