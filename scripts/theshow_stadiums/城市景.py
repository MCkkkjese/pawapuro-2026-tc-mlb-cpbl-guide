"""舊版城市景（OOTP 天空盒）→ 環景貼圖。每座用自己城市的；中外野＝zn／xn 接縫，順序 zn→xn→zp→xp（左到右）
道奇、紅人沒有舊景，沿用 The Show 遠景"""
import os,numpy as np,cv2
from PIL import Image
H=os.path.dirname(os.path.abspath(__file__));RT=H+'/../實況野球3D球場工具/mlb_3d_models/'
P=dict(BOS='Fenway_Park/Fenway_Park_2003',NYY='Yankee_Stadium/Yankee_Stadium_II_2009',CHC='Wrigley_Field/v27_Wrigley_Field_1979-2005',SF='Oracle_Park/Oracle_Park_2020',ATL='Truist_Park/Suntrust_Park_2017',PHI='Citizens_Bank_Park/Citizens_Bank_Park_2006',NYM='Citi_Field/Citi_Field_2015',SD='Petco_Park/Petco_Park_2015',SEA='TMobile_Park/T-Mobile_Park_2013',HOU='Minute_Maid_Park/Minute_Maid_Park_2000-2016',LAA='Angel_Stadium/Angel_Stadium_of_Anaheim_1998',BAL='Camden_Yards/Oriole_Park_at_Camden_Yards_2012',COL='Coors_Field/Coors Field_2018',ARZ='Chase_Field/Chase_Field_2020',CLE='Progressive_Field/Progressive_Field_2015',MIL='American_Family_Field/Miller_Park_2020',PIT='Three_Rivers_Stadium/Three_Rivers_Stadium_1975-2000_v1_4',DET='Comerica_Park/Comerica_Park_2000-2013_v1_4',TOR='Rogers_Centre/Rogers_Centre_2016_v1_4',TEX='Globe_Life_Park/Globe_Life_Park_2012',MIN='Target_Field/Target_Field_2010',STL='Busch_Stadium/Busch_Stadium_1997-2005_v1_4',KC='Kauffman_Stadium/Kauffman_Stadium_1995-2008_v1_4')
O=('zn','xn','zp','xp');BOT=.53;LO=.019   # 樓底取到 .53，放在仰角 1.1 度
def face(c,n,t):return np.array(Image.open(f'{RT}{P[c]}/sky_box_{t}/{n}.webp').convert('RGB')).astype('f4')
def blank():
    """乾淨天空＝所有球場同一像素的中位數"""
    f=H+'/天空中位.npy'
    if not os.path.exists(f):np.save(f,np.median(np.stack([face(c,n,'day')[:560] for c in P for n in O]),0).astype('f4'))
    return np.load(f)
def mask(a,S):
    h=S.shape[0];m=(np.abs(a[:h]-S).max(2)>13).astype(np.uint8);m[int(1024*.503):]=1;m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
    n,l,st,_=cv2.connectedComponentsWithStats(1-m,connectivity=4)
    for i in range(1,n):
        if st[i,4]<500:m[l==i]=1
    n,l,st,_=cv2.connectedComponentsWithStats(m,connectivity=8);k=l[h-1,0];m=(l==k).astype('f4')   # 只留連到地面的
    return np.vstack([m,np.ones((1024-h,1024),'f4')])
def load(c,ng):
    """→ 四面 2 倍圖、遮罩、樓頂高度"""
    S=blank();D=[];M=[];top=.5
    for n in O:
        m=mask(face(c,n,'day'),S);y=np.flatnonzero(m[:540].sum(1)>6);top=min(top,(y.min() if len(y) else 512)/1024);a=face(c,n,'night' if ng else 'day');b=cv2.resize(a,(2048,2048),interpolation=cv2.INTER_LANCZOS4);b=(b+.7*(b-cv2.GaussianBlur(b,(0,0),1.6))).clip(0,255);D.append(b);M.append(cv2.resize(cv2.erode(m,np.ones((2,2))),(2048,2048),interpolation=cv2.INTER_LINEAR))
    return D,M,top
def plan(top):
    """→ 垂直比例 s（v=BOT-s*(tan-LO)）、環景上緣仰角"""
    s=.3918;e=np.degrees(np.arctan((BOT-top)/s+LO))
    if e>24:s=.5;e=np.degrees(np.arctan((BOT-top)/s+LO))
    return s,float(np.clip(e+4,20,46))
def paint(im,L,s,emin,emax,ng,W,HS,clouds):
    D_,M_,_=L;el=np.radians(emax-(np.arange(HS)+.5)/HS*(emax-emin))[:,None];ed=np.degrees(el)[...,None]
    top,mid,hor=np.array([32,72,138.]),np.array([46,84,140.]),np.array([64,98,146.]);z=np.clip(ed/30,0,1);sky=np.where(z<.4,hor+(mid-hor)*z/.4,mid+(top-mid)*(z-.4)/.6)
    cl=cv2.resize(clouds(5,4*W,HS*2),(4*W,HS),interpolation=cv2.INTER_AREA)[...,None]*np.clip((ed-2.5)/4,0,1)*np.clip((emax-1.5-ed)/7,0,1)*.75;sky=sky*(1-cl)+np.array([118,132,152.])*cl
    if ng:sky=np.array([3,4,8.])+np.array([14,14,18.])*np.exp(-np.clip(ed,0,90)/9)
    sky=np.broadcast_to(sky,(HS,4*W,3));u=(np.arange(W)+.5)/W*np.pi/2-np.pi/4   # 面內水平角
    for i in range(4):   # 圖列 i＝方位 [i*90,(i+1)*90)；0 度＝中外野＝xn 面左緣
        q=(i+1)%4;src=D_[q]*(.6 if ng else .42)+(0 if ng else 3);t=np.tan(el)/np.cos(u)[None];v=BOT-s*(t-LO);dv=np.clip(v-BOT,0,None);vv=np.where(v>BOT,BOT-np.minimum(dv,.03),v)
        X=np.broadcast_to((np.tan(u)*.5+.5)*2048-.5,v.shape).astype('f4');Y=(vv*2048-.5).astype('f4');c=cv2.remap(src.astype('f4'),X,Y,cv2.INTER_AREA if 0 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);m=cv2.remap(M_[q],X,Y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)[...,None]
        g=np.concatenate([d[int(.515*2048):int(.53*2048)].reshape(-1,3) for d in D_]).mean(0)*(.6*.5 if ng else .42*.7);k=np.clip(dv/.035,0,1)[...,None];c=c*(1-k)+g*k;m=np.where(v[...,None]>.5,1,m);im[i*HS:(i+1)*HS,:,:3]=(sky[:,i*W:(i+1)*W]*(1-m)+c*m).clip(0,255)
    return im
