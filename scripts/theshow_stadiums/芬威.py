import 超解析 as SR
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import re,numpy as np,cv2,time,pickle
import 注入 as J,修正 as X;from 場景26 import Show
t0=time.time();s=Show('BOS',log=0);V=s.V.reshape(-1,3,12);DROP='PHGrass|BullpenGrass|Bullpendirt|PHDirt|PHLines|PHBases|phmound|PHBunt|dynamicbases|PHLogo|PHNet|fieldtarp'
RIB={'amber_8x1pitchstat':'BOSTON  RED SOX   *   FENWAY PARK','amber_8x1linescore':'WELCOME TO FENWAY PARK   EST. 1912','amber_5x1boxscr':'AMERICA\'S MOST BELOVED BALLPARK','amber_5x1battrstat':'GO  RED SOX','amber_5x1pitchcount':'BALL 0   STRIKE 0   OUT 0','amber_2x1':'FENWAY'}
SIGN4='Wall_BackRight|Wall_Right|Wall_Front|Wall_LeftSide|Section4_Signs|jumbo';SIGN2='backWall_logos|BackSigns|Section3_signs|BackCon_signs|newbalance|citgosign|rolling_sign|BullpenMidWall|playersalliance_logo|mlbts_sign'
_HD={}
def HD(im,k):
    h=(hash(im.tobytes()),k)
    if h not in _HD:_HD[h]=SR.up(im,k)
    return _HD[h]
D={}
for i,n in enumerate(s.names):
    w=s.mt==i
    if not w.any() or re.search(DROP,n):continue
    t=s.tn[i];im=s.img[s.mats[i][0]];glow=False
    for k,v in RIB.items():
        if t.startswith(k):im=J.ribbon(v,1024,{'8':128,'5':204,'2':512}[k[6]]);glow=True
    _k={'amber_8x1pitchstat':'pit','amber_8x1linescore':'line','amber_5x1boxscr':'line','amber_5x1battrstat':'bat','amber_5x1pitchcount':'line'};_k=next((v for k_,v in _k.items() if t.startswith(k_)),'auto' if re.match('jumbo_[1-4]$',t) else None)
    if _k:   # 計分板畫面（大螢幕.py）
        import 大螢幕,真實螢幕;im=真實螢幕.pic('BOS',大螢幕.uvasp(V[w]),_k);im=im if im is not None else 大螢幕.make('BOS',大螢幕.uvasp(V[w]),{'jumbo_3':'star','jumbo_4':'star'}.get(t,_k),大螢幕.bos_col,{'jumbo_2':1,'jumbo_3':2,'jumbo_4':1}.get(t,0));glow=True
    if re.search('jumbo|clock$|blue_neon|do_lgt|mlbts',t):glow=True
    if _k:pass
    elif re.search(SIGN4,n):im=HD(im,4)
    elif re.search(SIGN2,n):im=HD(im,2)
    q=V[w];p,nr,uv=q[...,:3].copy(),q[...,3:6].copy(),q[...,6:8].astype(float)
    h=(hash(im.tobytes()),glow);g=D.setdefault(h,dict(key=f'm{i}',names=[],P=[],N=[],U=[],img=im,glow=glow,far=bool(re.search('BackGround|GroundPlane',t))));g['names'].append('foul_pole' if t.startswith('foulpole') else t);g['P'].append(p);g['N'].append(nr);g['U'].append(uv)
gs=[]
for g in D.values():
    g.update(pos=np.concatenate(g.pop('P')),norm=np.concatenate(g.pop('N')),uv=np.concatenate(g.pop('U')));im=g['img'];al=J.cutout(im,g['uv'],g['pos'])>.015
    if not al:im=im.copy();im[...,3]=255
    if im.shape[1]>=im.shape[0]*2.4 and J.fits(g) and not g['glow']:
        import fold;from PIL import Image;k=fold.k_for(im.shape[1]/im.shape[0]);im=np.array(fold.atlas(Image.fromarray(im),k));g['pos'],g['norm'],g['uv']=fold.fold_geometry(g['pos'],g['norm'],g['uv'],k)
    gs.append(dict(g,img=im,src=im,alpha=al,gain=1.,fen=1,sign=bool(g['glow'] or re.search('|'.join((SIGN4,SIGN2,r'sign|ads|logo|letter|number|monster|citgo|banner|pennant|billb')),' '.join(g['names']),re.I))))
lay=lambda k:V[np.isin(s.mt,[i for i,n in enumerate(s.names) if re.search(k,n)])][...,:3].astype(float)
BULB=[]   # 燈塔上的燈泡面
for i,n in enumerate(s.names):
    if re.search('gm_lts_02|lights_0[2345]_01',n):
        q=V[s.mt==i];u=q[...,6:8].mean(1)%1;BULB.append(q[...,:3] if s.img[s.mats[i][0]].shape[0]<=128 else q[(u[:,0]>.42)&(u[:,0]<.64)&(u[:,1]>.31)][...,:3])
BULB=np.concatenate(BULB)
grass=lay(r'^PHGrass\||^BullpenGrass');dirt=lay(r'^PHDirt\||^Bullpendirt|^phmound')
occ=np.concatenate([g['pos'] for g in gs if not g['alpha'] and not g['far']])
import 環境 as E
def drop_blocks(gs):
    """拿掉綠色怪物正後方兩排糊掉的方塊樓（使用者要求）；後面露出城市景"""
    o=[]
    for g in gs:
        if any(n.startswith('BackGround_BaseColor') for n in g['names']):
            L=E.comps(g['pos'].astype(float));k=np.ones(len(L),bool)
            for u in np.unique(L):
                p=g['pos'][L==u].reshape(-1,3);a,b=p.min(0),p.max(0)
                if b[1]>15 and b[1]<24 and a[0]>-135 and b[0]<-50 and a[2]>-275 and b[2]<-95:k&=L!=u;print('拿掉方塊樓',a.round().tolist(),b.round().tolist(),int((L==u).sum()))
            g=dict(g,pos=g['pos'][k],norm=g['norm'][k],uv=g['uv'][k])
        o.append(g)
    return o
gs,far_=E.split(drop_blocks(gs));pan=E.panorama(far_,5)
occ0=np.concatenate([g['pos'] for g in gs if not g['alpha']])
def seats0():
    R=s.rows;n=R['n'];k=np.repeat(np.arange(len(n)),n);j=np.arange(n.sum())-np.repeat(np.cumsum(n)-n,n);W=lambda q:(q-[0,0,63.64])*.3048;P=W(R['p'][k].astype(float)+R['d'][k]*j[:,None]);F=s.fwd[k];Q=[]
    for c in np.unique(R['sec']):
        i=np.where(R['sec']==c)[0];a,b=i[0],i[-1]
        if len(i)>3:e=lambda t,u:R['p'][t].astype(float)+R['d'][t]*(n[t]-1)*u;Q.append(W(np.array([e(a,0),e(a,1),e(b,1),e(b,0)])))
    return P,np.arctan2(F[:,0],F[:,2]),np.array(Q)
S0=seats0();push=E.Push(occ0,S0[2],X.need);print('本壘後上層後移倍率',round(push.F,2),'分界高',push.y,round(push.cost,1))
gs=E.cement(gs)
for g in gs:push.apply(g)
_k=push.cap(occ0,(52,78,62));gs+=[_k] if _k else [];gs.append(E.apron(gs,grass,dirt))
occ=np.concatenate([g['pos'] for g in gs if not g['alpha']]);BULB=push(BULB)
def mow(x,z):   # 芬威招牌：外野交叉斜紋；內野同方向窄一點
    a=lambda ang,w:np.tanh(6*np.sin(np.pi*(x*np.cos(ang)+z*np.sin(ang))/w));r=np.hypot(x,z+19);o=1+.055*a(np.radians(45),7.)+.055*a(np.radians(-45),7.);i=1+.06*a(np.radians(45),4.2);k=np.clip((r-29)/2,0,1);return o*k+i*(1-k)
def seats():hk=push.headroom(S0[0])&E.nopit(S0[0],V[...,:3].astype(float));return push(S0[0][hk]),S0[1][hk],push(S0[2],whole=True)
if __name__=='__main__':
    import build_cpbl_mod as BM;P,Y,Q=seats();b,n=J.crowd(BM.RepackRdiIndex().read_chk('SPECTTK.CHK')[1],P,Y,Q);open(J.OUT+'/SPECT_KOBE.CHK','wb').write(b);print('觀眾',n,'／座位',len(P),'段',len(Q))
    LP=X.panels(BULB);np.save(J.OUT+'/燈_KOBE.npy',np.array(LP,float));import gds;_b,_,_=E.coords(gds.raw('GDSKOBE.CHK',0),V[...,:3].astype(float),LP,P,E.edger(V[...,:3].astype(float)));open(J.OUT+'/GDSKOBE.CHK','wb').write(_b);print('燈板',len(LP),[(c.round(0).tolist(),round(float(np.linalg.norm(r))*2,1),round(float(u[1])*2,1)) for c,r,u in LP]);W=J.fence(occ);J.atari('KOBE',W,'boston');np.save(J.OUT+'/牆_KOBE.npy',W);print('牆',[(int(a),round(np.hypot(x,z),1),round(h,1)) for a,(x,z,h) in zip(np.arange(-45,46,1.5),W)][::4])
    print('材質',len(gs),'三角',sum(len(g['pos']) for g in gs),round(time.time()-t0,1));J.finish(gs,occ,'KOBE','芬威',(.30,.85,.42),grass,dirt,mow,'02_turf.geo','00_soil.geo',hide=('07_standturf','11_ad_soil','bench','backnet','backfence','kanaami'),lamps=LP,pan=pan);print('秒',round(time.time()-t0,1))
