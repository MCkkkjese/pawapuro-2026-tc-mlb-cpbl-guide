import 超解析 as SR
import os
"""python 造球場.py NYY [看]   The Show 球場 → 遊戲檔（15 座共用）。加「看」只畫快速預覽不輸出"""
import sys,os;H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
import re,struct,time,numpy as np,cv2
import 注入 as J,修正 as X,別名;from 注入 import I,U,SC,chkmodel,area,Body,build_cpbl_mod,cpbl_assets;import txlib
from 場景26 import Show;from PIL import Image,ImageDraw,ImageFont
L32=('00_nturf','01_dirt','08_mound')
P=dict(   # 碼:(原廠底檔, 觀眾檔碼, 場名, 隊名, 主色, 副色, 草, 土, 丘)
 NYY=('KURASHIKI','KR','YANKEE STADIUM','NEW YORK YANKEES',(12,35,64),(196,206,211),*L32),
 LAD=('MATSUYAMA','MT','DODGER STADIUM','LOS ANGELES DODGERS',(0,60,130),(255,255,255),'00_turf_natural','00_dirt','12_mound'),
 CHC=('IRIS','IR','WRIGLEY FIELD','CHICAGO CUBS',(14,51,134),(204,52,51),'00_ground_artificial_turf','00_ground_dirt','09_mound'),
 SF=('UNIV','UN','ORACLE PARK','SAN FRANCISCO GIANTS',(28,26,24),(253,90,30),'00_soil_out','00_soil_in','12_mound'),
 ATL=('PFONE1','P1','TRUIST PARK','ATLANTA BRAVES',(19,39,79),(206,17,65),'00_ground_artificial_turf1','00_ground_dirt','09_mound'),
 PHI=('PFONE2','P2','CITIZENS BANK PARK','PHILADELPHIA PHILLIES',(150,16,40),(255,255,255),'00_ground_artificial_turf1','00_ground_dirt','09_mound'),
 NYM=('SCHOOL','SL','CITI FIELD','NEW YORK METS',(0,45,114),(252,89,16),'00_soil_out','00_soil_in','12_mound'),
 SD=('KASENJIKI','KK','PETCO PARK','SAN DIEGO PADRES',(47,36,29),(255,196,37),'00_shiba','00_soil','12_mound'),
 SEA=('DECK','DK','T-MOBILE PARK','SEATTLE MARINERS',(12,44,86),(0,150,146),'00_ground_artificial_turf','00_ground_dirt','09_mound'),
 HOU=('MALL','ML','DAIKIN PARK','HOUSTON ASTROS',(0,45,98),(235,110,31),'00_ground_artificial_turf','00_ground_dirt','09_mound'),
 LAA=('BLUE','BL','ANGEL STADIUM','LOS ANGELES ANGELS',(186,0,33),(255,255,255),'00_turf_pawaNX','02_ground','09_mound'),
 BAL=('SHIMIN','SH','ORIOLE PARK AT CAMDEN YARDS','BALTIMORE ORIOLES',(20,20,20),(223,70,1),'00_turf','01_soil','07_mound'),
 COL=('AZUMA','AZ','COORS FIELD','COLORADO ROCKIES',(51,0,111),(196,206,212),'01_turfgreen','01_turfred','09_mound'),
 ARZ=('PFONE4','P4','CHASE FIELD','ARIZONA DIAMONDBACKS',(167,25,48),(227,212,173),'00_ground_artificial_turf1','00_ground_dirt','09_mound'))
_L=('00_ground_artificial_turf1','00_ground_dirt','09_mound')   # 別名骨架（PFONE2）的草、土、丘
for _s in('SF','SEA','HOU'):P[_s]=P[_s][:6]+_L
P.update(CLE=('BOCCYAN','YM','PROGRESSIVE FIELD','CLEVELAND GUARDIANS',(0,56,93),(229,0,34),*_L),MIL=('AQUA','AQ','AMERICAN FAMILY FIELD','MILWAUKEE BREWERS',(18,40,75),(255,197,47),*_L),PIT=('PFONE3','P3','PNC PARK','PITTSBURGH PIRATES',(39,37,31),(253,184,39),*_L),DET=('HEATH','HT','COMERICA PARK','DETROIT TIGERS',(12,35,64),(250,70,22),*_L),TOR=('KENAF','KN','ROGERS CENTRE','TORONTO BLUE JAYS',(19,74,142),(232,41,28),*_L),TEX=('ERICA','ER','GLOBE LIFE FIELD','TEXAS RANGERS',(0,50,120),(192,17,31),*_L),MIN=('NUTMEG','NM','TARGET FIELD','MINNESOTA TWINS',(0,43,92),(211,17,69),*_L),STL=('CROWN','CW','BUSCH STADIUM','ST. LOUIS CARDINALS',(150,20,42),(254,219,0),*_L),CIN=('SALVIA','SV','GREAT AMERICAN BALL PARK','CINCINNATI REDS',(198,1,31),(255,255,255),*_L),KC=('RADISH','RD','KAUFFMAN STADIUM','KANSAS CITY ROYALS',(0,70,135),(189,155,96),*_L))
DROPL=r'^(PHgrass|PHdirt|PHLines|PHBases|PHmoundcolor|PHBunt|PHLogo|PHNet|PHDirtEdge|pitchersMound|PHChalklines|GeoNotUsed|PHRoofClosed\w*)$'
SIGN=r'sign|\bw*all_?l?ads|\|w*a?l*pad_?ads|\|ads?\d*_|billboard|title_|memorial|jumbo|together|sponsor|logo|billb|banner|_text|letter|wallpad|_pads|retired|number|mlbts|flag|mural|poster|emblem|pennant|citgo|clock_?face'
BULB=dict(NYY='LED_Light_low',LAD='LightStrutureLAD_Lattice',CHC='lightbank_light_(base|ddo)',SF='sf_lightbank_02_c',ATL='SP_steel_Light',PHI='phi_lights_01_light_base',NYM=r'PHalpha\|lights$',SD='sd_lightbank_02',SEA='atl_lights_01_c',HOU='lightbanklp_02_c|lightstdrfl01',LAA='^$',BAL='bal_lights_01_c',COL='litestandard',ARZ='lights001',CLE='cle_light_01_c',MIL='mil_lights_03_c',PIT='pit_light_01_c',DET='det_lights_01_basecolor',TOR='UpprLiteBank1234',TEX='upprlitebank1234',MIN=r'PHDither\|lights$|flood_light_d',STL='StadiumLights_SGN',CIN='light_stadium_base_01|cin_lights_02',KC='lightbulb|ctrfieldlights')
FONT='/System/Library/Fonts/Supplemental/Arial Narrow Bold.ttf'
def uvarea(u):a,b=u[:,1]-u[:,0],u[:,2]-u[:,0];return float(np.abs(a[:,0]*b[:,1]-a[:,1]*b[:,0]).sum()/2)
def fit(d,t,w,h):
    s=int(h)
    while s>6 and (d.textbbox((0,0),t,ImageFont.truetype(FONT,s))[2]>w):s-=2
    return ImageFont.truetype(FONT,s)
def _col(c,n=0):
    if c in P:return P[c][3] if n else (P[c][4],P[c][5])
    if c=='BOS':return 'BOSTON RED SOX' if n else ((14,34,64),(189,48,57))
    return '' if n else ({'WSH':(171,0,3),'CWS':(39,37,31),'TB':(9,44,92),'MIA':(0,119,200),'ATH':(0,56,49)}.get(c,(40,60,90)),(200,200,200))
def board(c,asp,n=0,kind='auto'):
    """大螢幕：真實照片（真實螢幕.py）；沒有照片的小條才用 大螢幕.py"""
    import 大螢幕,真實螢幕
    if c=='COL' and asp<=1.3:   # 山形螢幕上緣會被裁掉：畫面放下方 78%
        a=真實螢幕.pic(c,asp/.78,kind);T=int(1024/asp/64)*64;a=cv2.resize(a,(1024,int(T*.78)));o=np.zeros((T,1024,4),'u1');o[...,3]=255;o[...,:3]=(np.array(P[c][4])*.5).astype('u1');o[-a.shape[0]:]=a;return o
    a=真實螢幕.pic(c,asp,kind)
    if a is not None:return a
    if c=='COL' and asp<=1.3:   # 山形螢幕上緣會被裁掉：畫面放下方 78%
        a=大螢幕.make(c,asp/.78,kind,_col,n);a=cv2.resize(a,(1024,int(1024/asp/64*.78)*64));o=np.zeros((int(1024/asp/64)*64,1024,4),'u1');o[...,3]=255;o[...,:3]=(np.array(P[c][4])*.5).astype('u1');o[-a.shape[0]:]=a;return o
    return 大螢幕.make(c,asp,kind,_col,n)
_SUB=('jumbotron_rf','rf_jumbo','tex_b','abase_led','led_rf_small','jumbo_rf','jumbotronright_56x32','amber_2x1_videoboard','jumbotron2','atl_pitcher_batter','color_2x1_batstat','color_3x1batter','jumbo_3','jumbo_4')
def screen(c,t,im,q=None):
    """The Show 執行時才填內容的螢幕佔位圖 → 計分板畫面。q＝這塊螢幕的三角形，用來量實際長寬比"""
    r=_screen(c,t,im)
    if r is None or isinstance(r,np.ndarray):return r
    asp,n,kind=r;k=t.lower()
    if q is not None:
        import 大螢幕;v=大螢幕.uvasp(q);asp=v if v>.2 else asp
    if kind=='auto' and k in _SUB:n=1+sum(map(ord,k))%3;kind='star' if asp<4 else 'auto'
    elif kind=='auto' and c in('NYM','SF') and k=='color_2x1':kind,n='star',2
    return board(c,asp,n,kind)
def _r(a,n=0,k='auto'):return (a,0,k)
def _screen(c,t,im):
    """The Show 執行時才填內容的螢幕佔位圖 → 隊名看板"""
    k=t.lower();team,park=P[c][3],P[c][2];nick=team.split()[-1]
    if k=='jumboframe' or 'ivy' in k or re.search('^upperjumbo_|^jumboshield|^vert_sign_jumbo',k):return None   # 真的有圖案（圓形隊徽、草），不是佔位
    if k=='pitchclock' and im[...,2].mean()>110:return np.dstack([np.full((64,64,3),14,np.uint8),np.full((64,64),255,np.uint8)])
    if re.search('oots(?!_base)',k):return (8.,0,'oots')
    if k=='battername':return (8.,0,'bat')
    if k in('jumbotronb_lf','lf_jumbo_bottom'):return (8.,0,'pit')
    if k in('jumbotronb_rf','rf_jumbo_bottom'):return (8.,0,'bat')
    if k in('aloots','nloots','atl_oots_nl','atl_oots_al','manualboxscore','battername','tex_b','color_10_x_1'):return _r(8.)
    if k.startswith('tor_jumbotron_'):return (2. if 'center' in k else 4. if k[-2:] in('bl','br') else 8.,0,'auto' if k[-6:]=='center' else {'bl':'bat','br':'pit','tl':'line','tr':'count'}[k[-2:]])
    if k=='randomlfboard':return _r(8.,1)
    if k=='atl_pitcher_batter':return _r(1.8)
    if k=='chc_upperscore':k='ribbon'
    if re.search('ribbon|^lf_laser_[lr]$',k) and 'lazor' not in k:return J.ribbon(f'{team}   *   {nick}   *',1024,128,(255,255,255),tuple(int(v*.8+8) for v in P[c][4]))
    m=re.match(r'(amber|color)_(\d+)x(\d+)',k)
    if m:
        a=int(m[2])/int(m[3])
        q_=next((v for w,v in(('pitch','pit'),('batt','bat'),('line','line'),('box','line'),('score','line')) if w in k),None)
        if q_ and a>=3:return _r(max(a,5.),0,q_)
        if m[1]=='amber' and a>=3:return (max(a,5.),0,'line')
        if 0:return J.ribbon({'pitch':'BALL 0   STRIKE 0   OUT 0','line':f'WELCOME TO {park}','batt':f'GO  {nick}','box':team}.get(next((q for q in('pitch','line','batt','box') if q in k),''),f'{team}   *   {park}'),1024,int(np.clip(1024/a,128,512)))
        return _r(a,sum(map(ord,k)))
    if re.search(r'jumbo(?!pattern|tron_|tron_base)|^jumbotron(b)?_[lr]f|jumbotronright|^abase_led|^led_rf|^oots',k) and 'base_co' not in k and 'petco' not in k and 'oriol' not in k and 'mountain' not in k:return _r(8. if re.search('bottom|tronb_|oots',k) else 2.)
    if re.search('^(analog|digital)clock',k):return np.dstack([np.full((64,64,3),14,np.uint8),np.full((64,64),255,np.uint8)])
def load(c,log=1):
    s=Show(c,log=0);V=s.V.reshape(-1,3,12);D={};B=[];G0=[];D0=[];bx=[];ND={}
    for i,n in enumerate(s.names):
        w=s.mt==i;ly,t=n.split('|',1)
        if not w.any():continue
        q=V[w];cy=q[...,1].mean(1)
        if re.search('water',t,re.I) and np.abs(q[...,[0,2]]).max()>1400:   # 海灣水面是超大三角形，先切小再裁，並放低避免和草皮重疊
            import 環境 as E_;q=E_.halve(q.astype(float),lambda A:(np.abs(A[...,[0,2]]).max((1,2))>1400)&(np.abs(A[...,[0,2]]).min(1).max(1)<1400)&(np.linalg.norm(A[:,[1,2,0],:3]-A[:,[0,1,2],:3],axis=2).max(1)>150),16).astype('f4');q[...,1]=np.minimum(q[...,1],-2.);cy=q[...,1].mean(1)
        q=q[(cy>-60)&(np.abs(q[...,[0,2]]).max((1,2))<1400)]
        if not len(q):continue
        bad=~np.isfinite(q[...,6:8]).all((1,2))|(np.abs(q[...,6:8]).max((1,2))>1e5)
        if bad.any():q=q.copy();q[bad,:,6:8]=.5
        lo=ly.lower()
        if lo in('phgrass','bullpengrass') or lo in('phdirt','bullpendirt','phmoundcolor'):
            flat=q[...,1].max()<.35 or lo.startswith('ph')
            if flat:
                if lo!='phmoundcolor' or re.search('dry|dirt',t):(G0 if 'grass' in lo else D0).append(q[...,:3].astype(float))
                continue
        elif re.search(DROPL,ly,re.I) or re.search('fieldtarp',t,re.I):continue
        elif lo in('dynamicbases',) and re.search('^base|homeplate|cleat|mound_pad|dry',t,re.I):continue
        if c=='LAD' and t.startswith('c5_groundAtlas3'):   # 中外野黑牆上穿出來的木條（The Show 模型本來就有的散件）
            m_=q[...,:3].mean(1);q=q[~((m_[:,1]>8)&(np.abs(m_[:,0])<25))]
            if not len(q):continue
        im=s.img[s.mats[i][0]];sc=screen(c,t,im,q);glow=sc is not None or bool(re.search(r'neon|do_lgt',t,re.I));k=1;pic=False
        if sc is not None or lo.startswith('ui'):   # 螢幕常和牆板同一平面，往前推一點
            fn=np.cross(q[:,1,:3]-q[:,0,:3],q[:,2,:3]-q[:,0,:3]);fn=fn/np.maximum(np.linalg.norm(fn,axis=1,keepdims=True),1e-9);fn*=np.sign((fn*(np.array([0,5,-45.])-q[...,:3].mean(1))).sum(1,keepdims=True)+1e-9);q=q.copy();q[...,:3]+=(fn*(.12 if q[...,1].mean()>2 else .02))[:,None]
        if sc is not None:im=sc
        elif re.search(SIGN,n,re.I) and not re.search(r'normal|scoreboard_?sid',t,re.I):
            e=q[...,6:8];ua=uvarea(e)*im.shape[0]*im.shape[1];den=np.sqrt(ua/max(area(q[...,:3]).sum(),1e-6));k=int(np.clip(2**np.ceil(np.log2(max(60/max(den,1),1))),1,4))
            while max(im.shape[:2])*k>2048 and k>1:k//=2
        elif not lo.startswith('ph') or 'shell' in lo or 'dither' in lo or 'alpha' in lo:   # 其他看得到細節、又被拉大的貼圖也放大
            m_=q[...,:3].mean(1);z_=(np.hypot(m_[:,0],m_[:,2])<170)&(m_[:,1]<25);u_=q[...,6:8]
            if z_.any() and im[...,:3].reshape(-1,3).std(0).max()>28 and np.ptp(u_,axis=1).max()<1.02 and max(im.shape[:2])<=512:
                den=np.sqrt(uvarea(u_[z_])*im.shape[0]*im.shape[1]/max(area(q[z_][...,:3]).sum(),1e-6));k=2 if den<30 else 1
                if max(im.shape[:2])>=128:
                    w_,d_,A_=pictorial(q[...,:3].astype(float),u_.astype(float),im)
                    if A_[w_].sum()>12:pic=True;k=2
        parts=[(q,glow,0)]
        if re.search(BULB[c],n,re.I):
            u=q[...,6:8].mean(1)%1;hh,ww=im.shape[:2];a=cv2.blur(im,(5,5));l=a[np.floor(u[:,1]*hh).astype(int)%hh,np.floor(u[:,0]*ww).astype(int)%ww,:3].max(1).astype(float);up=q[...,1].mean(1)>(26 if c!='ATL' else 50);hi=up&(l>=(.55 if c!='ATL' else .8)*np.percentile(l[up],95) if up.any() else up)&(np.hypot(q[...,0].mean(1),q[...,2].mean(1))<230);B.append(q[hi][...,:3].astype(float));parts=[(q[~hi],False,0),(q[hi],True,min(8.,235/max(np.percentile(l[hi],80),20)) if hi.any() else 1)]
        for q,glow,b in parts:
            if not len(q):continue
            r=np.hypot(q[...,0].mean(1),q[...,2].mean(1));far=(r>235)|bool(re.search('^background$',lo))
            for f in(0,1):
                z=q[far==bool(f)]
                if len(z):
                    h=(hash(im.tobytes()),glow,f,k);g=D.setdefault(h,dict(key=f'm{i}',names=[],P=[],im=im,k=k,glow=glow,far=bool(f),boost=b));g['pic']=g.get('pic',False) or pic;g['names'].append('foul_pole' if re.search('foul_?pole',t,re.I) else t);g['P'].append(z)
    gs=[]
    for g in D.values():
        q=np.concatenate(g.pop('P'));im=g.pop('im');k=g.pop('k');im=SR.up(im,k) if k>1 else im.copy();p,uv=q[...,:3].copy(),q[...,6:8].astype(float);al=J.cutout(im,uv,p)>.015
        if not al:im[...,3]=255
        # 場內貼地平面壓低，免得和草皮互相搶畫
        n_=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);fl=(np.abs(n_[:,1])>.95*np.linalg.norm(n_,axis=1))&(np.abs(p[...,1]).max(1)<.07)
        if fl.any():p[fl,:,1]-=.12
        gs+=crop(dict(g,pos=p,norm=q[...,3:6].copy(),uv=uv,img=im,src=im,alpha=al,gain=1.,sign=bool(g['glow']) or g.get('pic',False) or bool(re.search(SIGN,' |'.join(['']+g['names']),re.I)) and not re.search('tree|frame',' '.join(g['names']),re.I)))
    if log:print(c,'材質',len(gs),'三角',sum(len(g['pos']) for g in gs),'放大招牌',sum(1 for h in D if h[3]>1),'燈泡面',sum(map(len,B)),'草/土',sum(map(len,G0)),sum(map(len,D0)),flush=True)
    return s,gs,np.concatenate(G0),np.concatenate(D0),np.concatenate(B) if B else np.zeros((0,3,3))
def pictorial(p,uv,im):
    """面上有強烈圖案（標誌、字）的三角形：取樣 28 點看亮度落差；回傳遮罩與每面密度"""
    h,w=im.shape[:2];t=np.array([(a/6,b/6) for a in range(7) for b in range(7-a)]);B=np.c_[1-t.sum(1),t];q=np.einsum('sk,nkc->nsc',B,uv)%1;c=im[(q[...,1]*h).astype(int).clip(0,h-1),(q[...,0]*w).astype(int).clip(0,w-1),:3].astype('f4');m=p.mean(1);r=np.hypot(m[:,0],m[:,2]);A=area(p)
    e,f=uv[:,1]-uv[:,0],uv[:,2]-uv[:,0];d=np.sqrt(np.abs(e[:,0]*f[:,1]-e[:,1]*f[:,0])/2*h*w/np.maximum(A,1e-6));n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);up=np.abs(n[:,1])/np.maximum(np.linalg.norm(n,axis=1),1e-9)
    return (c.std(1).max(1)>48)&(r>55)&(r<175)&(m[:,1]<26)&(m[:,2]<-15)&(A>1.2)&(d>5)&(d<60)&(up<.6),d,A
def crop(g,cell=16):
    """只留貼圖有用到的矩形（廣告大圖常一半是空的）；幾塊互不相連就拆開，省下的空間留給畫質"""
    im=g['img'];h,w=im.shape[:2];u=g['uv']-np.floor(g['uv'].min(1,keepdims=True)+1e-3)
    if g['glow'] or u.max()>1.02 or max(h,w)<256:return [g]
    lo=np.floor(u.min(1)*[w,h]/cell).astype(int).clip(0);hi=np.ceil(u.max(1)*[w,h]/cell).astype(int).clip(1,[-(-w//cell),-(-h//cell)]);R=np.unique(np.hstack([lo,hi]),axis=0)
    if len(R)>4000:return [g]
    O=R.copy()   # 重疊或相鄰的合併
    while 1:
        n=len(O);keep=[]
        for r in O:
            for k in keep:
                if r[0]<=k[2] and k[0]<=r[2] and r[1]<=k[3] and k[1]<=r[3]:k[:2]=np.minimum(k[:2],r[:2]);k[2:]=np.maximum(k[2:],r[2:]);break
            else:keep.append(r.copy())
        O=np.array(keep)
        if len(O)==n:break
    px=((O[:,2]-O[:,0]+1)*(O[:,3]-O[:,1]+1)).sum()*cell*cell
    if px>h*w*.8 or len(O)>24:
        O=np.array([[*O[:,:2].min(0),*O[:,2:].max(0)]]);px=((O[:,2]-O[:,0]+1)*(O[:,3]-O[:,1]+1)).sum()*cell*cell
        if px>h*w*.8:return [g]
    o=[];q=np.hstack([lo,hi]);left=np.ones(len(q),bool)
    for t,(a,b,c_,d) in enumerate(O):
        m=left&(q[:,0]>=a)&(q[:,1]>=b)&(q[:,2]<=c_)&(q[:,3]<=d);left&=~m
        if not m.any():continue
        x0,y0,x1,y1=max(a*cell-4,0),max(b*cell-4,0),min(c_*cell+4,w),min(d*cell+4,h);i=im[y0:y1,x0:x1].copy();o.append(dict(g,key=f"{g['key']}_{t}",pos=g['pos'][m],norm=g['norm'][m],uv=(u[m]*[w,h]-[x0,y0])/[x1-x0,y1-y0],img=i,src=i))
    assert not left.any();return o
def seats(s,push):
    R=s.rows;n=R['n'];k=np.repeat(np.arange(len(n)),n);j=np.arange(n.sum())-np.repeat(np.cumsum(n)-n,n);W=lambda q:(q-[0,0,63.64])*.3048;Q=[];Pt=W(R['p'][k].astype(float)+R['d'][k]*j[:,None]);F=s.fwd[k]
    for c in np.unique(R['sec']):
        i=np.where(R['sec']==c)[0];a,b=i[0],i[-1]
        if len(i)>3:e=lambda t,u:R['p'][t].astype(float)+R['d'][t]*(n[t]-1)*u;Q.append(W(np.array([e(a,0),e(a,1),e(b,1),e(b,0)])))
    m=Pt[:,1]>-20;return push(Pt[m]),np.arctan2(F[m,0],F[m,2]),push(np.array([q for q in Q if q[...,1].min()>-20]))
def dugout(s):
    """休息區地板中心（一壘側座標；三壘側鏡射後平均）與地板高度"""
    V=s.V.reshape(-1,3,12)[...,:3].astype(float);n=np.cross(V[:,1]-V[:,0],V[:,2]-V[:,0]);a=np.linalg.norm(n,axis=1)/2;c=V.mean(1);m=(np.abs(n[:,1])>1.9*a)&(c[:,1]<-.35)&(c[:,1]>-2.2)&(np.abs(c[:,0])>12)&(np.abs(c[:,0])<46)&(c[:,2]>-27)&(c[:,2]<14)&(a>.02);o=[]
    if not m.any():return None
    y=np.round(c[m,1],1);h=max(set(y),key=lambda v:a[m][y==v].sum())
    for sg in(1,-1):
        k=m&(np.abs(c[:,1]-h)<.12)&(c[:,0]*sg>0)
        if a[k].sum()>8:q=(c[k]*a[k,None]).sum(0)/a[k].sum();o.append((q[0]*sg,q[2],a[k].sum()))
    return np.array(o),h
# ── 位置分配 ──
def slots(raw,label=''):
    M=chkmodel.parse(raw);I.detect_flags(M);r=I.pick_region_slots(M,raw)[2];kept=I.pick_slots(M)[1];used=set(kept)|{t for m in M['mats'] for s in m['subs'] for t in s[3:]};no=("dmy","tamp","mound","dirt","mark","foot","spike","groundcol");ok=lambda t:t['idx'] not in used and not any(w in t['name'].lower() for w in no);n5=[t for t in M['tex'] if t['fmt']==71 and ok(t)][2:]
    return {k:(len(r[k]['opaque']),len(r[k]['alpha'])) for k in('sky','out','in')},sum(t['fmt']==75 and ok(t) for t in M['tex'])+sum(t['w']==t['h']>=64 for t in n5)-3
def _flags(M):
    import collections
    op=collections.Counter(m['flags'] for m in M['mats'] if m['mesh'] and m['mesh']['name'].split('_')[1]=='p03').most_common(1)[0][0];bit=op&-op;F=tuple(sorted({m['flags'] for m in M['mats'] if m['mesh'] and not m['flags']&1}));I.FL=dict(ops=F,abit=0,alpha=(),region=F);return I.FL
LEG=lambda m:m['mesh'] and 'PFONE' in m['mesh']['name'] and '_p00_' in m['mesh']['name']   # 飛空球場的雲海不要
def _dead(M):
    """遊戲不照一般方式畫的網格：L_/S_stairs（有觀眾時改用 T 檔）與帶特殊位元的少數標記"""
    import collections
    st=lambda m:bool(re.search(r'_[LS]_stairs',m['mesh']['name']));mm=[m for m in M['mats'] if m['mesh'] and m['mesh']['name'].split('_')[1] in('p02','p03','p06','p07')];n=collections.Counter(m['flags'] for m in mm if not st(m));op=n.most_common(1)[0][0];sf={m['flags'] for m in mm if st(m)}-{op}
    return lambda m:st(m) or m['flags'] in sf or m['flags']!=0 and n[m['flags']]<3
def _pick(M,raw=None):
    """透明只看部件：p06/p07 都會處理透明；p02/p03 都不會；p00 最先畫、不寫深度（只放遠景與天空）"""
    kept=[m for m in M['mats'] if m['mesh'] and not LEG(m) and any(k in m['mesh']['name'].lower() for k in I.KEEP) and 'ad_turf' not in m['mesh']['name'].lower()];kt={t for m in kept for s in m['subs'] for t in s};SS=I.std_light_values(raw,M)[1]
    dead=_dead(M)
    def ok(m,p,mx=1):
        e=m['mesh'];return e and e['name'].split('_')[1] in p and ('p00' in p or not dead(m)) and m['nsub']<=mx and e['stride']==60 and len(e['vtx_counts'])==m['nsub'] and len(m['subs'][0])>=3 and not any(k in e['name'].lower() for k in I.KEEP+('bench','shadow','score')) and I.mat_field(raw,m,I.SHADER_OFF)==SS and M['tex'][m['subs'][0][0]]['fmt']==75 and ('p00' in p or m['flags'] in I.FL['ops'])
    def g(*p):   # 多段網格只在該部件單段的不夠用時才借
        o=[m for m in M['mats'] if ok(m,p)];return o if len(o)>=6 or 'p00' in p else o+[m for m in M['mats'] if ok(m,p,4) and m['nsub']>1]
    zs=[m['off'] for m in kept if '_p00_' in m['mesh']['name']];Z=[m for m in M['mats'] if ok(m,('p00',),12) and 'sora' not in m['mesh']['name'] and m['off']>max(zs,default=-1)];return kept,kt,dict(sky=dict(opaque=Z,alpha=[],own=bool(zs)),out=dict(opaque=g('p03'),alpha=g('p07')),**{'in':dict(opaque=g('p02'),alpha=g('p06'))})
def _assign(groups,R,label):
    o=[];Z=sorted(R['sky']['opaque'],key=lambda m:m['off']);S=[g for g in groups if g.get('slot')=='p00']
    for g in S:
        if Z:o.append((g,Z.pop(0)))
        else:   # 沒有遠景槽：天空放外野區，靠深度排在最後面
            print('  ',label,'天空改放外野區',g['key']);o.append((g,R['out']['opaque'].pop()))
    far=[g for g in groups if g.get('slot')=='far']
    for g in far:o.append((g,Z.pop(0)))
    done={id(g) for g in S+far};used=set()
    for r in('out','in'):
        q=[g for g in groups if g['region']==r and id(g) not in done];a=[g for g in q if g['alpha']];b=[g for g in q if not g['alpha']];A=list(R[r]['alpha']);O=list(R[r]['opaque']);assert len(a)<=len(A),(label,r,'透明',len(a),len(A));o+=list(zip(a,A));pool=O+A[len(a):];assert len(b)<=len(pool),(label,r,len(b),len(pool));o+=list(zip(b,pool));print(f'  [{label}] {r} 透明 {len(a)}/{len(A)} 實體 {len(b)}/{len(pool)}')
    return o
I.detect_flags=_flags;I.pick_region_slots=_pick;I.assign_regions=_assign;I.merge_to_fit=lambda g,n,l:g
# ── 併圖：每組圖同時帶日、夜兩版（8 通道） ──
MAXT=21000
def both(g):
    n=J.tint(g,True)
    if g.get('boost',0)>1:n=n.copy();n[...,:3]=(n[...,:3]*g['boost']/1.5).clip(0,255)
    return dict(g,img=np.concatenate([J.tint(dict(g,glow=g['glow'] and not g.get('boost')),False),n],2))
def unit(g):
    u=g['uv']-np.floor(g['uv'].min(1,keepdims=True)+1e-3);return u if u.max()<=1.02 else None
def bins(gs,size=2048,pad=8):
    """多張大圖的貨架排列；回傳每張裝了哪些"""
    o=[]
    for g in sorted(gs,key=lambda g:(-g['img'].shape[0],-g['img'].shape[1])):
        h,w=g['img'].shape[:2];h2,w2=min(h+2*pad,size),min(w+2*pad,size)
        for b in o:
            if b['t']+len(g['pos'])>MAXT:continue
            for sh in b['s']:
                if h2<=sh[1] and sh[2]+w2<=size:b['g'].append((g,sh[2],sh[0]));sh[2]+=w2;b['t']+=len(g['pos']);break
            else:
                if b['y']+h2<=size:b['s'].append([b['y'],h2,w2]);b['g'].append((g,0,b['y']));b['y']+=h2;b['t']+=len(g['pos'])
                else:continue
            break
        else:o.append(dict(s=[[0,h2,w2]],y=h2,t=len(g['pos']),g=[(g,0,0)]))
    return o
def atlas(b,key,reg,al,pad=8):
    if len(b['g'])==1:return b['g'][0][0]
    hh=b['y'];S=2048
    for s in(256,512,1024):
        if hh<=s and max(sh[2] for sh in b['s'])<=s:S=s;break
    A=np.zeros((S,S,8),np.uint8);A[...,[3,7]]=0 if al else 255;Pp=[];N=[];Q=[];nm=[]
    for g,x,y in b['g']:
        h,w=g['img'].shape[:2];p=pad if max(h,w)+2*pad<=S else 0;q=np.pad(g['img'],((p,p),(p,p),(0,0)),'edge');A[y:y+q.shape[0],x:x+q.shape[1]]=q;u=np.clip(unit(g),.5/np.array([w,h]),1-.5/np.array([w,h]));Q.append((u*[w,h]+[x+p,y+p])/S);Pp.append(g['pos']);N.append(g['norm']);nm+=g['names']
    return dict(key=key,names=nm,pos=np.concatenate(Pp),norm=np.concatenate(N),uv=np.concatenate(Q),img=A,alpha=al,region=reg)
def retile(g,cap):
    im=g['img'];h,w=im.shape[:2];S=max(512,h,w);wild=np.ptp(g['uv'],axis=1).max(1)>400;g=dict(g,uv=np.where(wild[:,None,None],g['uv'][:,:1]%1,g['uv'])) if wild.any() else g;g=dict(g,uv=g['uv'].astype(float)-np.floor(g['uv'].astype(float).min(1,keepdims=True)));a,b=max(1,S//w),max(1,S//h);A=np.concatenate([g['pos'],g['norm'],g['uv']/[a,b]],2).astype(float)
    if np.ceil(np.ptp(A[...,6],axis=1)).sum()+np.ceil(np.ptp(A[...,7],axis=1)).sum()>cap*2:return None
    A=J.cutlines(J.cutlines(A,1,6),1,7);A=A[area(A[...,:3])>1e-7]
    if len(A)>cap or not len(A):return None
    u=A[...,6:8]-np.floor(A[...,6:8].mean(1,keepdims=True));return dict(g,pos=A[...,:3].astype('f4'),norm=A[...,3:6].astype('f4'),uv=np.clip(u,0,1),img=np.tile(im,(b,a,1)))
def shrink(g,k=2):
    im=g['img'];h,w=im.shape[:2];f=lambda a:cv2.resize(a,(max(w//k,4),max(h//k,4)),interpolation=cv2.INTER_AREA);return dict(g,img=np.dstack([f(im[...,:4]),f(im[...,4:])]),full=g.get('full',im))
def density(g):
    u=g['uv'];h,w=g['img'].shape[:2];return np.sqrt(uvarea(u)*h*w/max(area(g['pos']).sum(),1e-6))
def split(g):
    n=len(g['pos']);k=-(-n//MAXT)
    if k<2:return [g]
    i=np.argsort(np.arctan2(g['pos'][...,0].mean(1),g['pos'][...,2].mean(1)));return [dict(g,**{t:g[t][j] for t in('pos','norm','uv')}) for j in np.array_split(i,k)]
def plan(gs,n,tag,reg,al):
    """把材質併到 n 個位置以內；重要（面積大、細節多）的保留獨立"""
    gs=[x for g in gs for x in split(g)]
    if len(gs)<=n:return gs
    solo=[];pk=[]
    for g in gs:
        if unit(g) is None:
            r=retile(g,3000) or retile(g,9000 if len(g['pos'])>2500 else 6000);(solo if r is None else pk).append(g if r is None else r)
        else:pk.append(g)
    imp=lambda g:area(g['pos']).sum()*(float(g['img'][...,:3].std())+3);lost=0;sg_=0;lg_=[]
    for turn in range(60):
        px=lambda g:(g['img'].shape[0]+16)*(g['img'].shape[1]+16);pk.sort(key=px)
        for m in range(2,len(pk)+1):
            if m<len(pk) and len(solo)+len(pk)-m+max(1,sum(map(px,pk[:m]))//(2048**2))>n:continue
            b=bins(pk[:m])
            if len(solo)+len(pk)-m+len(b)<=n:
                o=[atlas(q,f'併{k}{"透" if al else ""}@{tag}',reg,al) for k,q in enumerate(b)];print(f'   {tag}{"透明" if al else "實體"} {len(gs)}→{len(solo)+len(pk)-m+len(b)}（獨立 {len(solo)+len(pk)-m}、大圖 {len(b)}）縮圖 {lost}（招牌 {sg_}）輪 {turn}');print('     被縮招牌',[x for x in lg_ if x[1]>0][:12],'獨立',[(g['names'][0][:22],g['img'].shape[:2],unit(g) is None) for g in solo+pk[m:]][:16]) if lost else None;return [dict(g,img=g['full']) if g.get('sign') and 'full' in g else g for g in solo+pk[m:]]+o   # 自己佔一個位置的招牌用回全尺寸
        if len(solo)>max(1,n//3):   # 重複鋪貼又切不動的：取平均色
            solo.sort(key=imp);g=solo.pop(0);c=g['img'].reshape(-1,8).mean(0).round().astype(np.uint8);c[[3,7]]=255;pk.append(dict(g,img=np.tile(c,(8,8,1)),uv=np.full_like(g['uv'],.5)))
            if len(solo)>max(1,n//3):continue
        far_=lambda g:float(np.median(np.hypot(g['pos'][...,0],g['pos'][...,2]+40)))+25   # 畫面上每像素塞了幾個貼圖點：越多越不需要那麼細
        see=lambda g:density(g)*far_(g)*np.sqrt(np.sqrt(px(g)))*(.08 if g.get('sign') else 1)
        big=sorted([g for g in pk if min(g['img'].shape[:2])>=(128 if g.get('sign') else 32)],key=lambda g:-see(g))[:max(2,len(pk)//12)];ids={id(g) for g in big};sg_+=sum(1 for g in big if g.get('sign'));lg_+=[(g['names'][0][:24],int(g.get('sign',0)),g['img'].shape[:2],int(density(g)),int(far_(g))) for g in big if g.get('sign')];lost+=len(ids);pk=[shrink(g) if id(g) in ids else g for g in pk]
    raise SystemExit((tag,'併不進',len(gs),n,'獨立',len(solo),'大圖',len(bins(pk))))
def planA(gs,n,r):
    """透明組：至少留一張 1024 以下的圖（觀眾排要共用它的另一半）"""
    o=plan(gs,n,r,r,True);ok=lambda g:max(g['img'].shape[:2])<=1024 and g['img'][...,3].min()<100 and unit(g) is not None and not g['glow']
    if n<2 or any(ok(g) for g in o if not str(g['key']).startswith('_')):return o
    c=sorted([x for g in gs for x in split(g) if unit(x) is not None and not x['glow'] and max(x['img'].shape[:2])<=900],key=lambda g:g['img'].shape[0]*g['img'].shape[1]);best=None
    for k in range(1,len(c)+1):
        b=bins(c[:k],size=1024)
        if len(b)>1:break
        if any(g['img'][...,3].min()<100 for g in c[:k]):best=(b[0],k)
    if not best:print('   ',r,'沒有可拆出的小透明圖');return o
    b,k=best;ids={id(g) for g in c[:k]};rest=[x for g in gs for x in split(g)];rest=[g for g in rest if id(g) not in ids]
    if len(rest)+0==len([x for g in gs for x in split(g)]):   # split 會產生新物件時用內容比對
        key={(g['key'],len(g['pos']),float(g['pos'].sum())) for g in c[:k]};rest=[g for g in rest if (g['key'],len(g['pos']),float(g['pos'].sum())) not in key]
    A=atlas(b,'小透@'+r,r,True);A=dict(A,glow=False);print('   ',r,'另留小透明圖',A['img'].shape[:2],'含',k);return (plan(rest,n-1,r,r,True) if rest else [])+[A]
def sq(im):
    h,w=im.shape[:2];s=int(2**np.ceil(np.log2(max(h,w,64))));return im if h==w==s else cv2.resize(im,(s,s),interpolation=cv2.INTER_CUBIC)
def arrange(gs,occ,raws):
    J.bake(gs);J.shade(gs,occ);S=[slots(r) for r in raws.values()];mn=lambda r,i:min(q[0][r][i] for q in S);tex=min(q[1] for q in S);z=mn('sky',0);print('  槽 遠景',z,'外',mn('out',0),mn('out',1),'內',mn('in',0),mn('in',1),'可用貼圖',tex)
    far=[both(dict(g,region='out')) for g in gs if g['far'] and not g['alpha']];nz=max(0,min(z-1-(1 if len(raws)==1 else 0),4));o=[]
    near=[g for g in gs if not(g['far'] and not g['alpha'])]
    if nz and far:
        f=plan(far,nz,'遠景','out',False)
        for g in f:g['slot']='far'
        o+=f
    else:near+=[g for g in gs if g['far'] and not g['alpha']]
    no,na=mn('out',0),mn('out',1);J.WIDE=74. if no+na>=20 else 66.;q=[both(g) for g in J.regions(near)];no-=z<1;io,ia=mn('in',0),mn('in',1);lim=tex-len(o)-1;tot=no+na+io+ia
    if tot>lim:   # 貼圖張數不夠時按比例少用
        cap=[no,na,io,ia];nd=[]
        for rr,al in(('out',0),('out',1),('in',0),('in',1)):
            w=[g for g in q if g['region']==rr and bool(g['alpha'])==bool(al)];nd.append(max(sum((g['img'].shape[0]+16)*(g['img'].shape[1]+16) for g in w)/2048**2,sum(len(g['pos']) for g in w)/15000)+.3 if w else 0)
        B=[1 if v else 0 for v in nd]
        while sum(B)<lim:
            c=[i for i in range(4) if nd[i] and B[i]<cap[i]]
            if not c:break
            B[max(c,key=lambda i:nd[i]/B[i])]+=1
        print('   貼圖有限，分配',lim,B,np.round(nd,1).tolist());tight=B
    else:tight=None
    for r,a,b in(('out',no,na),('in',io,ia)):
        A=[g for g in q if g['region']==r and g['alpha']];O=[g for g in q if g['region']==r and not g['alpha']];nA=min(b,max(1,int(b*.6)) if len(O)>a else b)
        if tight:a,b=tight[:2] if r=='out' else tight[2:];nA=b
        nA=max(nA,min(b,4)) if not tight else nA;A=planA(A,nA,r) if A else [];o+=A+plan(O,a+b-len(A),r,r,False)
    return o
def ownsky(raw):
    M=chkmodel.parse(raw);I.detect_flags(M);return I.pick_region_slots(M,raw)[2]['sky']['own']
def daysky(seed=1):
    """白天天空：漸層＋雲；貼圖橫軸在相鄰扇面間鏡射，所以左右對稱才接得起來"""
    g=X.sky();S=1024;e=(90-np.linspace(0,1,S)*102)[:,None];t=np.exp(-np.clip(e,0,90)/24.);c=np.array([64,112,186.])*(1-t)[...,None]+np.array([176,204,232.])*t[...,None];return dict(g,key='日空',names=['day_sky'],img=np.dstack([np.repeat(c,S,1).clip(0,255),np.full((S,S),255)]).astype(np.uint8)[::2,::2],src=None)
# ── 場地 ──
def bigimg(B,i,a):
    s=a.shape[0];t=B.T[i];mips,blob,bh,offs=I.TEX_TPL[s];c=t['chunk'];w=struct.pack_into
    if t['fmt']!=75:B.hdr[c+0x54]=0x4B;B.hdr[c+0x8C]=0x4D
    w('<III',B.hdr,c+0x40,s,s,mips);w('<I',B.hdr,c+0x70,blob);w('<II',B.hdr,c+0x7C,s,s);w('<II',B.hdr,c+0x90,mips,blob);w(f'<{mips}I',B.hdr,c+0x98,*offs)
    for z in range(mips,16):
        if c+0x98+z*4<c+0xDC:w('<I',B.hdr,c+0x98+z*4,0)
    w('<I',B.hdr,c+0xDC,bh);e=cpbl_assets.encode_bc7_swizzle(np.ascontiguousarray(a),dict(t,w=s,h=s,blob=blob,bh=bh),orig_body=bytes(B.hdr));assert len(e)==blob;B.gpu[t['slot']]=bytes(e);B.sizes[t['slot']]=blob
def verts(raw,e,n=12):return np.frombuffer(raw,np.uint8,e['v_cnt']*e['stride'],e['v_off']).reshape(-1,e['stride'])
def hide(B,m):
    e=m['mesh'];k=e['slot_idx'];o=e['v_off']-e['gpu_off'];b=bytearray(B.gpu[k]);v=np.frombuffer(b,np.uint8,e['v_cnt']*e['stride'],o).reshape(-1,e['stride']).copy();v[:,:12]=np.tile(np.array([0,-500,0],'<f4'),(len(v),1)).view(np.uint8);b[o:o+v.size]=v.tobytes();B.gpu[k]=bytes(b);struct.pack_into('<6f',B.hdr,e['chunk_pos']+0x24,-.5,-500.5,-.5,.5,-499.5,.5)
def neutral(B,i):
    """舊球場的草土混合遮罩（BC1）整張改成正常球場（神戶）用的固定值"""
    global _LB
    if '_LB' not in globals():
        r=gdsraw('DKOBE.CHK');M=chkmodel.parse(r);t,o=[x for x in txlib.locate(r) if '_ground_lbm' in x[0]['name']][0];_LB=r[o:o+8]
    t=B.T[i];assert t['fmt']==71;n=len(B.gpu[t['slot']]);B.gpu[t['slot']]=(_LB*(n//8+1))[:n];print('   草土遮罩改中性',t['name'],_LB.hex())
def gdsraw(n):
    import gds
    return gds.raw(n,0)
def macro(grass,night,mow,shadow,x0,z0,L,W=2048):
    x,z=np.meshgrid(x0+(np.arange(W)+.5)/W*L,z0+(np.arange(W)+.5)/W*L);G=np.zeros((W,W),np.uint8)
    for t in ((grass[...,[0,2]]-[x0,z0])/L*W*16-8).round().astype(np.int32):cv2.fillConvexPoly(G,t,255,cv2.LINE_AA,4)
    G=cv2.GaussianBlur(cv2.dilate(G,np.ones((3,3),np.uint8)),(5,5),0)/255.;kg,kd=(U.KOSHIEN_MACRO_RGB_NIGHT,U.HIROSHIMA_MACRO_RGB_NIGHT) if night else (U.KOSHIEN_MACRO_RGB,U.HIROSHIMA_MACRO_RGB);N=J.光影_noise;gr=((1+N(W,.035,1.2,3)+N(W,.02,.2,4))*mow(x,z))[...,None]*kg;d=1+N(W,.045,1.1,8)+N(W,.025,.2,9)
    for cx,cz,r,k in((0,.6,1.9,.09),(0,-18.4,1.5,.06),(19.4,-19.4,1.7,.08),(-19.4,-19.4,1.7,.08),(0,-38.8,1.7,.08),(26,-27,3.2,.05),(-26,-27,3.2,.05),(11,-43,3.2,.05),(-11,-43,3.2,.05)):d=d-k*np.exp(-((x-cx)**2+(z-cz)**2)/r**2)   # 踩踏處略深
    new=gr*G[...,None]+(d[...,None]*kd)*(1-G[...,None])
    if not night:
        s=8;q=J.vis(np.stack([x[::s,::s].ravel(),0*x[::s,::s].ravel()+.05,z[::s,::s].ravel()],1),np.broadcast_to([0,1.,0],(x[::s,::s].size,3)),shadow,48).reshape(W//s,W//s,2);f=cv2.resize((1-.42*(1-q[...,1])-.22*(1-q[...,0])).astype('f4'),(W,W),interpolation=cv2.INTER_CUBIC);new*=cv2.GaussianBlur(f,(9,9),0)[...,None]
    return np.dstack([new.clip(0,255),np.full((W,W),255.)]).astype(np.uint8)
def ground(body,raw,c,grass,dirt,night,mow,shadow,wall):
    tn,sn,mn_=P[c][6:9];B=Body(body);O=chkmodel.parse(raw);om={m['mesh']['name']:m for m in O['mats'] if m['mesh']};g1=B.mats('p01_ground');pick=lambda k:[m for m in g1 if m['mesh']['name'].endswith(k+'.geo') or re.search(r'__'+k+r'(_pawa)?\.geo',m['mesh']['name'])][0];mt,ms=pick(tn),pick(sn)
    # 投手丘形狀併進紅土；本壘圈用 13 呎圓補滿
    e=[m for m in O['mats'] if m['mesh'] and '__'+mn_ in m['mesh']['name']][0]['mesh'];v=verts(raw,e);mv=v[:,:24].copy().view('<f4').astype(float);x=np.frombuffer(raw,'<u2',e['i_cnt'],e['i_off']).astype(int);q3=np.stack([x[:-2],x[1:-1],x[2:]],1);q3=q3[(q3[:,0]!=q3[:,1])&(q3[:,1]!=q3[:,2])&(q3[:,0]!=q3[:,2])];mound=mv[:,:3][q3];mh=J.hull(mv[:,[0,2]]);
    if c=='SD':   # 底檔（河堤球場）是方形丘，改用 The Show 的圓丘
        w=Show('SD',log=0,seats=0);k=[i for i,n in enumerate(w.names) if n.lower().endswith('|drymound')];mound=w.V.reshape(-1,3,12)[np.isin(w.mt,k)][...,:3].astype(float);mh=J.hull(mound.reshape(-1,3)[:,[0,2]])
    a=np.linspace(0,2*np.pi,49)[:-1];ring=np.c_[np.cos(a),np.sin(a)]*3.97
    dirt=J.carve(J.carve(dirt,mh),ring);grass=J.carve(J.carve(grass,mh),ring);disc=np.zeros((48,3,3));disc[:,1,[0,2]]=ring;disc[:,2,[0,2]]=np.roll(ring,-1,0);grass[...,1]=0;dirt[...,1]=0;gx,gz=np.meshgrid(np.arange(-75,75,5.),np.arange(-75,35,5.));gx,gz=gx.ravel(),gz.ravel();pt=lambda i,j:np.stack([gx+5*i,0*gx-3,gz+5*j],1);apron=np.concatenate([np.stack([pt(0,0),pt(0,1),pt(1,1)],1),np.stack([pt(0,0),pt(1,1),pt(1,0)],1)])   # 底板：遊戲隱藏內野看台時不露出天空
    full=np.concatenate([grass-[0,.2,0],dirt,disc,mound,apron])
    allp=np.concatenate([grass,dirt]).reshape(-1,3);lo=allp[:,[0,2]].min(0)-1.5;hi=allp[:,[0,2]].max(0)+1.5;L=float((hi-lo).max());x0,z0=(lo+hi)/2-L/2;don=np.concatenate([verts(raw,om[m['mesh']['name']]['mesh'])[:,:12].copy().view('<f4')[:,[0,2]] for m in(mt,ms)]);dh=J.hull(don);ce=np.array([0,-55.])
    def clampin(p):   # 原廠光照圖只涵蓋原本的場地；超出的點往內縮
        q=np.asarray(p,float)-ce;t=np.full(len(q),1e9)
        for a_,b_ in zip(dh-ce,np.roll(dh-ce,-1,0)):
            n=np.array([b_[1]-a_[1],a_[0]-b_[0]]);n=n if n@a_>0 else -n;d=q@n;t=np.where(d>1e-9,np.minimum(t,(a_@n)/np.maximum(d,1e-9)),t)
        return ce+q*np.minimum(1,t*.96)[:,None]
    for m,T in((ms,full),(mt,grass)):
        T=T.copy();T[...,1]-=.012;n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])[:,1];T=T[np.abs(n)>1e-7];n=n[np.abs(n)>1e-7];T[n<0]=T[n<0][:,::-1];o0=om[m['mesh']['name']]['mesh'];v0=verts(raw,o0);p0=v0[:,:12].copy().view('<f4');Xo=np.c_[p0[:,0],p0[:,2],np.ones(len(p0))];fitc=lambda o:np.linalg.lstsq(Xo,np.nan_to_num(v0[:,o:o+4].copy().view('<f2').astype(float)),rcond=None)[0]
        u,ix=np.unique(T.reshape(-1,3).astype('<f4').round(4),axis=0,return_inverse=True);assert len(u)<65000;v=np.tile(v0[len(v0)//2],(len(u),1));v[:,:12]=u.astype('<f4').view(np.uint8).reshape(-1,12);v[:,12:24]=np.tile(np.array([0,1,0],'<f4'),(len(u),1)).view(np.uint8)
        k=np.flatnonzero(u[:,1]>-.007)
        if m is ms and len(k):dd=((u[k,None]-mv[None,:,:3])**2).sum(2).argmin(1);v[k,12:24]=mv[dd,3:6].astype('<f4').view(np.uint8).reshape(-1,12)
        Xa=np.c_[u[:,0],u[:,2],np.ones(len(u))];Xc=np.c_[clampin(u[:,[0,2]]),np.ones(len(u))]
        for o in(24,28,32,36,40):
            f=fitc(o);sc=1/max(np.sqrt(abs(np.linalg.det(f[:2]))),1e-9);w=(Xa if o==24 or sc<25 else Xc)@f
            if o in(32,40):w=((u[:,[0,2]]-[x0,z0])/L).clip(.002,.998)
            v[:,o:o+4]=np.ascontiguousarray(w.astype('<f2')).view(np.uint8).reshape(-1,4)
        t=ix.reshape(-1,3);t=t[(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2])];t=np.concatenate([t,t[:,[0,2,1]]]);B.mesh(m['mesh'],v.tobytes(),t,u.min(0),u.max(0));print('   場地',m['mesh']['name'][-26:],'頂點',len(u),'三角',len(t)//2)
    keep=[];hid=[]
    for m in g1:
        n=m['mesh']['name'].split('__')[-1][:-4]
        if m is mt or m is ms:continue
        if re.search(r'line|(home_?base|_home$|_base|plate|catcher|11_base|05_bbox_pawa|spike|tsuchi)',n) and not re.search('base_soil|nextb|line_turf_?hei',n) and m['mesh']['stride']!=68:keep.append(n);stretch(B,raw,m,om,wall) if 'line' in n else 0
        else:hide(B,m);hid.append(n)
    for k in('bench','dugout'):
        for m in B.mats(k):
            if '_p01_' not in m['mesh']['name']:hide(B,m);hid.append(k)
    cl=0;om_all={e['name']:e for e in O['meshes']}
    for e in B.M['meshes']:   # 舊球場的護網、圍欄與全部投影網格（遊戲即時陰影用）
        if '_p01_' in e['name'] and 'shadow_obj' not in e['name']:continue
        o_=om_all.get(e['name'])
        if o_ and (o_['v_cnt'],o_['i_cnt'])!=(e['v_cnt'],e['i_cnt']):continue   # 這格已經換成新球場的零件，不能清
        if re.search('shadow_obj|backnet|backfence|kanaami',e['name']):hide(B,dict(mesh=e));cl+=1
    print('   清掉舊護網與投影網格',cl)
    for i in {i for m in(mt,ms) for i in B.ids(m) if '_lbm' in B.T[i]['name'] and B.T[i]['w']>8}:neutral(B,i)
    print('   場地保留',keep,'隱藏',sorted(set(hid)))
    kg,kd=U.load_ref_textures();it,is_=B.ids(mt)[0],B.ids(ms)[0]
    if it==is_:
        is_=struct.unpack_from('<H',raw,om[ms['mesh']['name']]['off']+12)[0];assert is_!=it,'草土共用同一張細節圖';struct.pack_into('<H',B.hdr,ms['off']+12,is_)
    B.setimg(it,U.make_detail_img(kg,B.tdict(it)['w'],night));B.setimg(is_,U.make_detail_img(kd,B.tdict(is_)['w'],night));a=macro(grass,night,mow,shadow,x0,z0,L)
    for i in {struct.unpack_from('<H',B.hdr,m['off']+18)[0] for m in(mt,ms)}:assert '_lym' in B.T[i]['name'],B.T[i]['name'];bigimg(B,i,a)
    return B.done(),a
def stretch(B,raw,m,om,wall):
    """白線長度配合新球場的標竿距離"""
    e=m['mesh'];k=e['slot_idx'];o=e['v_off']-e['gpu_off'];b=bytearray(B.gpu[k]);v=np.frombuffer(b,np.uint8,e['v_cnt']*e['stride'],o).reshape(-1,e['stride']).copy();p=v[:,:12].copy().view('<f4');r=np.hypot(p[:,0],p[:,2]);on=(np.abs(np.abs(p[:,0])+p[:,2])<1.2)&(r>45)
    if not on.any():return
    R=r[on].max()
    for sg,w in((-1,wall[0]),(1,wall[-1])):
        t=on&(np.sign(p[:,0])==sg);d=np.hypot(w[0],w[1])-.1
        if t.any():p[t]*=np.c_[(45+(r[t]-45)*(d-45)/(r[t].max()-45))/r[t]]*[1,0,1]+[0,1,0]
    v[:,:12]=p.astype('<f4').view(np.uint8).reshape(-1,12);b[o:o+v.size]=v.tobytes();B.gpu[k]=bytes(b);struct.pack_into('<6f',B.hdr,e['chunk_pos']+0x24,*map(float,p.min(0)-.05),*map(float,p.max(0)+.05));print('   白線',e['name'][-24:-4],'原長',round(float(R),1),'→',round(np.hypot(*wall[0][:2]),1),round(np.hypot(*wall[-1][:2]),1))
def glowtex(S=512):
    """左半：光暈四分之一（中心在右下）；右半：發光面"""
    y,x=np.mgrid[0:S,0:S]/(S-1.);a=np.zeros((S,S));h=S//2;r=np.hypot(1-x[:h,:h]*S/h,1-y[:h,:h]*S/h);a[:h,:h]=np.clip(1-r,0,1)**2.2*.75+np.exp(-(r/.16)**2)*.5;u=np.abs(np.linspace(-1,1,S-h))[None];w=np.abs(np.linspace(-1,1,S))[:,None];s=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1));a[:,h:]=s((1-u)/.35)*s((1-w)/.35);a=a.clip(0,1);a[[0,-1]]=0;a[:,[0,h-1 if 0 else 0,-1]]=0;c=np.array([255,250,236.]);return np.dstack([a[...,None]*0+c*np.clip(a*1.6,0,1)[...,None],a*255]).clip(0,255).astype(np.uint8)
def panels(P):
    if not len(P):return []
    c=P.mean(1);o=[];t=np.degrees(np.arctan2(c[:,0],-(c[:,2]+45)))
    for L in X.panels(P,1.5):
        w=np.linalg.norm(L[1])*2
        if w<=18:o.append(L);continue
        d=L[1]/np.linalg.norm(L[1]);n=int(np.ceil(w/14));q=P[(np.abs(c-L[0])<=np.abs(L[1])+np.abs(L[2])+2.5).all(1)];s=(q.mean(1)-L[0])@d
        for i in range(n):
            k=(s>=-w/2+w*i/n)&(s<=-w/2+w*(i+1)/n)
            if k.any():o+=X.panels(q[k],8.)
    m=[]   # 很近的燈板合成一塊，數量壓在合理範圍
    for L in sorted(o,key=lambda L:-np.linalg.norm(L[1])*np.linalg.norm(L[2])):
        if all(np.linalg.norm(L[0]-k[0])>5.5 for k in m):m.append(L)
    return m[:40]
def rooflamps(occ):
    """天使球場：燈裝在屋頂前緣，模型裡沒有燈泡面 → 沿屋頂前緣排燈組"""
    p=occ.reshape(-1,3).astype(float);p=p[(p[:,1]>30)&(p[:,1]<45)&(np.hypot(p[:,0],p[:,2]+45)<140)];a=np.degrees(np.arctan2(p[:,0],p[:,2]+45));r=np.hypot(p[:,0],p[:,2]+45);o=[]
    for t in np.arange(-95,96,19.):
        k=np.abs(a-t)<3
        if k.sum()<3:continue
        i=np.flatnonzero(k)[r[k]<np.percentile(r[k],8)+.5];R=r[i].min()-.4;y=float(np.median(p[i,1]));w=np.radians(t);d=np.array([np.sin(w),0,np.cos(w)]);o.append((d*R+[0,y+.5,-45],np.array([d[2],0,-d[0]])*4.5,np.array([0,.9,0])))
    return o
def lamps(B,LP):
    if not LP:return print('   沒有燈板')
    vis=set()
    for m in B.M['mats']:
        e=m['mesh']
        if e and struct.unpack_from('<f',B.hdr,e['chunk_pos']+0x28)[0]>-490:vis|=set(B.ids(m))
    no=("dmy","tamp","mound","dirt","mark","foot","spike","groundcol");f=[i for i,t in B.T.items() if i not in vis and not any(w in t['name'].lower() for w in no) and t['fmt'] in(75,71) and t['w']==t['h']];f.sort(key=lambda i:B.T[i]['fmt']!=75);ti=f[0];bigimg(B,ti,glowtex())
    for back,part in((0,'_p07_'),(1,'_p06_')):
        ms=[m for m in B.M['mats'] if m['mesh'] and part in m['mesh']['name'] and m['mesh']['stride']==16 and m['nsub']==1 and re.search('halation|flare|light_?core|shade|toge|standflame|highway_light',m['mesh']['name']) and not re.search('kasen_h|exit|room|bench|wall|window',m['mesh']['name'])];ms.sort(key=lambda m:('halation' not in m['mesh']['name'],m['mesh']['name']))
        if not ms:ms=[m for m in B.M['mats'] if m['mesh'] and part in m['mesh']['name'] and m['mesh']['stride']==16 and m['nsub']==1]   # 道奇外野沒有光暈網格 → 借同部件的燈
        Q=[]
        for c,r,u in LP:
            if (c[2]>0)!=back:continue
            w,h=np.linalg.norm(r),np.linalg.norm(u);d=r/w;U_=np.array([0,1.,0])
            q=lambda a,b,X0,X1:[[*(c+d*a*x+U_*b*y),X0[0]+(X1[0]-X0[0])*s,X0[1]+(X1[1]-X0[1])*t] for x,y,s,t in((0,0,1,1),(1,0,0,1),(1,1,0,0),(0,1,1,0))]
            for sx in(-1,1):
                for sy in(-1,1):Q.append(q(sx*(w+7+h),sy*(7+h*1.6),(.004,.004),(.496,.496)))
            W_,H_=w*1.12+.7,h*1.3+.5;Q.append([[*(c+d*W_*x+U_*H_*y),.75+.245*x,.5+.49*y] for x,y in((-1,-1),(1,-1),(1,1),(-1,1))])
        if not Q or not ms:print('   燈光',part,'燈板四邊形',len(Q),'可用網格',len(ms));continue
        m=ms[0];e=m['mesh'];Q=np.array(Q,float);v=np.zeros((len(Q)*4,16),np.uint8);v[:,:12]=Q[...,:3].reshape(-1,3).astype('<f4').view(np.uint8).reshape(-1,12);v[:,12:]=Q[...,3:].reshape(-1,2).astype('<f2').view(np.uint8).reshape(-1,4);b=np.arange(len(Q))[:,None]*4;t=np.concatenate([b+[0,1,2],b+[0,2,3]]);t=np.concatenate([t,t[:,::-1]]);p=Q[...,:3].reshape(-1,3);B.mesh(e,v.tobytes(),t,p.min(0)-.1,p.max(0)+.1);struct.pack_into('<H',B.hdr,m['off']+12,ti);print('   燈光',part,'燈板',len(Q)//5,'→',e['name'][-34:])
MOW=dict(NYY=(45,7,0),LAD=(45,9,1),CHC=(0,8,2),SF=(20,9,0),ATL=(45,6,1),PHI=(0,7,1),NYM=(30,8,0),SD=(45,8,2),SEA=(0,9,0),HOU=(45,7,1),LAA=(30,7,1),BAL=(45,9,0),COL=(0,8,1),ARZ=(45,8,0),CLE=(45,8,1),MIL=(0,8,0),PIT=(30,8,0),DET=(45,9,0),TOR=(0,8,2),TEX=(45,8,1),MIN=(20,8,0),STL=(45,8,0),CIN=(0,7,0),KC=(45,9,1))
def mower(c):
    A,w,k=MOW[c]
    def f(x,z):
        b=lambda a,w:np.tanh(6*np.sin(np.pi*(x*np.cos(np.radians(a))+z*np.sin(np.radians(a)))/w));o=1+.055*b(A,w)+(.055*b(A-90,w) if k<2 else 0);i=1+.055*b(0 if A else 45,4.4);t=np.clip((np.hypot(x,z+19)-29)/2,0,1);return o*t+i*(1-t)
    return f
def gdsfix(c,s):
    import gds
    d=dugout(s)
    if d is None:return print('   休息區 找不到地板')
    o,h=d;x,z=np.average(o[:,:2],axis=0,weights=o[:,2]);print('   休息區 地板中心',o.round(1).tolist(),'高',h)
    try:b=gds.raw(f'GDS{P[c][0]}.CHK',int(P[c][0] not in 別名.FULL))
    except AssertionError:return print('   GDS 不支援，維持原位')
    t=gds.text(b);r=t
    for k,v in(('X',x*10),('Z',z*10)):
        m=re.search(rb'BENCH_POS_'+k.encode()+rb' ([-0-9.]+)',r);n=f'{v:.6f}'[:len(m[1])];assert len(n)==len(m[1]);r=r[:m.start(1)]+n.encode()+r[m.end(1):]
    assert len(r)==len(t);open(f'{J.OUT}/GDS{P[c][0]}.CHK','wb').write(b[:32]+bytes(q^0x5f for q in r));print('   休息區錨點',round(x,1),round(z,1))
def fence(gs):
    q=np.concatenate([g['pos'] for g in gs if not g['far']]);W=np.array(J.fence(q),float);r=np.hypot(W[:,0],W[:,1]);a=np.arctan2(W[:,0],W[:,1]);h=W[:,2].copy();n=len(r);md=lambda v,k:np.array([np.median(v[max(0,i-k):i+k+1]) for i in range(n)]);bad=(r>150)|(r>md(r,3)+6);g=~bad;r[bad]=np.interp(a[bad],a[g],r[g]);h[bad]=np.interp(a[bad],a[g],h[g]);h=np.maximum(h,np.minimum(md(h,2),4.));return [(float(R*np.sin(t)),float(R*np.cos(t)),float(H)) for R,t,H in zip(r,a,h)]
class Quick(SC.Scene):
    def __init__(s,gs,night):
        s.V=[];s.mt=[];s.mats=[];s.names=[];s.tn=[];s.img=[];s.keep=[];s.night=night;s.crowd=0
        for i,g in enumerate(gs):
            A=np.zeros((len(g['pos']),3,12),'<f4');A[...,:3]=g['pos'];A[...,3:6]=g['norm'];A[...,6:8]=g['uv'];s.V.append(A);s.mt.append(np.full(len(A),i,'<i4'));s.mats.append([i,-1,int(bool(g['alpha'])),0]);s.names.append(g['names'][0]);s.tn.append('');s.img.append(np.ascontiguousarray(g['img'][...,4:] if night and g['img'].shape[2]==8 else g['img'][...,:4]))
        s.V=np.concatenate(s.V);s.mt=np.concatenate(s.mt);s.mats=np.array(s.mats,'<i4');s.T=(SC.Tex*len(s.img))()
        for i,a in enumerate(s.img):q=SC.mips(a);b=np.concatenate([z.reshape(-1) for z in q]).astype(np.uint8);s.keep.append(b);s.T[i]=SC.Tex(b.ctypes.data,a.shape[1],a.shape[0],len(q))
CAMS=(((0,1.9,4.5),(0,4,-60),60),((0,14,-118),(0,9,10),58),((25,3,-40),(-60,12,5),58),((0,40,54),(0,0,-6),40),((0,95,90),(0,0,-50),62),((-6,1.7,-10),(32,1,-3),50))
def main(c,look=0):
    import 環境 as E,特殊座位
    t0=time.time();stem=P[c][0]
    if 'PFONE' in 別名.name('D'+stem):I.KEEP=tuple(k for k in I.KEEP if k not in('kumo','sora'))
    s,gs,grass,dirt,bulb=load(c);gs,far=E.split(gs);pan=E.panorama(far,1+sum(map(ord,c))%50);ident=lambda p:p;Pt,Y,Q0=seats(s,ident);occ0=np.concatenate([g['pos'] for g in gs if not g['alpha']]);push=E.Push(occ0,Q0,X.need);print(c,'本壘後上層後移倍率',round(push.F,2),'分界高',push.y,round(push.cost,1))
    gs=E.cement(gs)
    for g in gs:push.apply(g)
    k=push.cap(occ0,CAP.get(c,(96,96,94)));gs+=[k] if k else [];gs.append(E.apron(gs,grass,dirt))
    hk=push.headroom(Pt);hk=np.asarray(hk)&E.nopit(Pt,s.V.reshape(-1,3,12)[...,:3].astype(float)) if np.asarray(hk).dtype==bool else hk;Pt=push(Pt[hk]);Y=Y[hk];Q=push(Q0,whole=True);oc=np.concatenate([g['pos'] for g in gs if not g['alpha']]);bulb=push(bulb) if len(bulb) else bulb;LP=panels(bulb) or rooflamps(oc);np.save(f'{J.OUT}/燈_{stem}.npy',np.array(LP,float));print(c,'燈板',len(LP),[c_.round(0).astype(int).tolist() for c_,_,_ in LP][:12])
    V=s.V.reshape(-1,3,12)[...,:3].astype(float);b,_,_=E.coords(gdsraw('GDSPFONE2.CHK' if stem=='PFONE4' else f'GDS{stem}.CHK'),V,LP,Pt,E.edger(V));open(f'{J.OUT}/GDS{stem}.CHK','wb').write(b)
    rdi=build_cpbl_mod.RepackRdiIndex();raws={d:rdi.read_chk(別名.name(d+stem+'.CHK'))[1] for d in 'DN' if 別名.name(d+stem+'.CHK') in set(rdi.names)};sh=(.30,.85,.42);wall=fence(gs);print(c,'牆',[(int(a),round(float(np.hypot(x,z)),1),round(float(h),1)) for a,(x,z,h) in zip(np.arange(-45,46,1.5),wall)][::5]);o=arrange(gs,oc,raws);print(c,'位置總數',len(o),'秒',round(time.time()-t0),flush=True)
    try:J.atari(stem,wall,c);np.save(f'{J.OUT}/牆_{stem}.npy',wall)
    except AssertionError as x:print('   牆判定檔略過',x)
    b,n=J.crowd(rdi.read_chk('SPECTTK.CHK')[1],Pt,Y,Q);b,k,hd=特殊座位.fix(b);open(f'{J.OUT}/SPECT_{stem}.CHK','wb').write(b);print(c,'觀眾',n,'／座位',len(Pt),'隱藏空塊',hd)
    for d,raw in raws.items():
        if d not in os.environ.get('ONLY','DN'):continue   # ONLY=N：只重做夜間版
        ng=d=='N';nn=J.nightshade(o,oc,LP) if ng else [g['norm'] for g in o];G=[dict(g,norm=x,img=sq(g['img'][...,4:] if ng else g['img'][...,:4])) for g,x in zip(o,nn)]+[E.dome(pan,ng)]
        b,_=I.build_chk(raw,G,d+stem);b,mac=ground(b,raw,c,grass.copy(),dirt.copy(),ng,mower(c),sh,wall)
        if ng:B=Body(b);lamps(B,LP);b=B.done()
        J.check(b,raw);open(f'{J.OUT}/{d}{stem}.CHK','wb').write(b);cv2.imwrite(f'{J.OUT}/{d}{stem}_場地色彩.jpg',mac[...,2::-1]);print(c,d,'完成',round(len(b)/1e6,1),'MB 秒',round(time.time()-t0),flush=True)
CAP=dict(CHC=(58,82,66))
if __name__=='__main__':main(sys.argv[1],len(sys.argv)>2)
