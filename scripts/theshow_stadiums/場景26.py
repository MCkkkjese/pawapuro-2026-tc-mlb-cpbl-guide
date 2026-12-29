"""The Show 26 球場 → 預覽用場景（公尺、本壘原點）。Show(碼).render(cam,tgt,fov)"""
import sys,os,re,numpy as np,collections
import xml.etree.ElementTree as ET
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H+'/../球場預覽')
import scene as SC
from romfs import read,IDX;from model26 import load;import tex26 as TX
FT=.3048;HOME=63.64
def pick(names):
    n=[x for x in names if not re.search('rough|normal|metal(ness|lic)|emissive|_nrm|_norm\\b|^gray_|spec(map|ular|_|$)|^ffffff$',x,re.I)]
    d=[x for x in n if x.lower().startswith('dry')]
    return (d or n or names or [None])[0]
class Tex:
    """一個 .TEX 檔，名稱→圖（只解用到的）"""
    def __init__(s,path):s.b=read(path);s.e={e['name'].lower():e for e in TX.entries(s.b)};s.c={}
    def get(s,n):
        n=n.lower()
        if n not in s.c:s.c[n]=TX.image(s.b,s.e[n]) if n in s.e else None
        return s.c[n]
def tris(m):
    """逐件：名稱清單、圖層、旗標、(n,8) 頂點 [xyz 法線 uv]、三角形"""
    ST=m['ST'];sig={}
    D=[(i,r) for i,(_,_,r) in enumerate(m['D']) if r is not None];info={}
    for i,r in D:
        bv=r[15];one=(r[10]&0xffff)==1
        if bv:
            t=(r[32]//bv,) if one else tuple(r[k]//bv for k in(32,39,46));c=[g for g,s in ST.items() if tuple(s[k] for k in sorted(s))==t];info[i]=c[0] if c else None
    for i,r in D:
        if i in info:continue
        nx=[info[j] for j,q in D if j in info and q[13]==r[12] and q[15]==r[3]];one=(r[10]&0xffff)==1
        c=[g for g in ST if (len(ST[g])==1)==one and (len(m['E'][g])==r[12] and len(m['S'][g,0][0])==r[3])]
        info[i]=nx[0] if nx and nx[0] is not None else c[0] if c else (min(ST) if r[12]<=len(m['E'][min(ST)]) else None)
    f4=lambda a,o,n:a[:,o:o+4*n].copy().view('<f4');f2=lambda a,o,n:a[:,o:o+2*n].copy().view('<f2').astype('f4')
    for i,r in D:
        g=info[i]
        if g is None:yield i,None,None,None;continue
        s=ST[g];a=m['S'][g,0][0][r[15]:r[15]+r[3]];x=m['E'][g][r[13]:r[13]+r[12]].astype(int);n=len(a)
        if len(x)==0 or x.max()>=n:yield i,None,None,None;continue
        v=np.zeros((n,8),'f4');v[:,:3]=f4(a,0,3);v[:,4]=1
        if len(s)==1 and s[0]==28:v[:,3:6]=f2(a,16,3);v[:,6:8]=f2(a,24,2)
        elif len(s)==1:pass
        else:
            b=m['S'][g,1][0][r[15]:r[15]+r[3]];v[:,3:6]=f2(b,8 if s[1]==16 else 0,3);v[:,6:8]=f2(m['S'][g,2][0][r[15]:r[15]+r[3]],0,2)
        yield i,g,v,x.reshape(-1,3)
def euler(r):
    a,b,c=np.radians(r);X=np.array([[1,0,0],[0,np.cos(a),-np.sin(a)],[0,np.sin(a),np.cos(a)]]);Y=np.array([[np.cos(b),0,np.sin(b)],[0,1,0],[-np.sin(b),0,np.cos(b)]]);Z=np.array([[np.cos(c),-np.sin(c),0],[np.sin(c),np.cos(c),0],[0,0,1]]);return Z@Y@X
class Show(SC.Scene):
    self_light=1;night=False;crowd=0
    def __init__(s,code,props=1,seats=1,lite=1,skip='occlusion|PHDepthOnly|PHGrassshadow|PHpattern',log=1):
        s.code=code;s.names=[];s.tn=[];s.pc={};s.img=[];s.mats=[];VV=[];MT=[];ix={};s.bad=[];root=f'NSW/STADIUMS/{code}/'
        def add(path,tx,M4,layer=None,tag=''):
            m=load(path);T=[Tex(t) for t in tx if t in IDX]
            for i,g,v,x in tris(m):
                f=m['fl'][i] if m['fl'] is not None else (1,0,0,0);L=m['lay'];nm=[m['tex'][p[1]] for p in m['M'][i][1] if p[3]==0x12345 and p[1]<len(m['tex'])];ln=s.layer(m,i)
                if v is None:s.bad.append((path,i));continue
                if not f[0]&1 or re.search(skip,ln,re.I) or not [q for q in nm if q.lower()!='none']:continue
                t=pick(nm);im=None
                for q in T:
                    im=q.get(t) if t else None
                    if im is not None:break
                k=(t,ln) if im is not None else ('缺',ln)
                if im is None:s.bad.append((path,i,t));im=np.full((4,4,4),160,np.uint8)
                if k not in ix:
                    ix[k]=len(s.mats);a=im[...,3];al=1 if a.mean()<235 and (a<100).any() else 0;s.img.append(im);s.mats.append([len(s.img)-1,-1,al,1 if re.search('Lines|Bases|Logo|DirtEdge|Bunt',ln) else 0]);s.names.append(f'{ln}|{t}');s.tn.append(str(t))
                p=v[:,:3]@M4[:3,:3].T+M4[:3,3];n=v[:,3:6]@M4[:3,:3].T;n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-6)
                A=np.zeros((len(x)*3,12),'<f4');q=x.ravel();A[:,:3]=(p[q]-[0,0,HOME])*FT;A[:,3:6]=n[q];A[:,6:8]=v[q,6:8];VV.append(A.reshape(-1,3,12));MT.append(np.full(len(x),ix[k],'<i4'))
        add(root+'SCENE',[root+'TEXTURES_COLOR.TEX'],np.eye(4));s.main=sum(map(len,VV))
        if props:
            C=collections.Counter()
            for e in ET.fromstring(read(root+'PROPS.XML')).iter('instance'):
                n=e.findtext('model').upper();g=lambda t,d:np.array([float(v) for v in e.findtext(t,d).split()])
                if e.get('visible')=='0' or (lite and re.search('GATORA|_CUP|BASEBALL_BAT|_BAT$|HELMET',n)):continue
                c=[d+n for d in(root+'PROPS/','NSW/STADIUMS/PROPS/') if d+n+'.MOD' in IDX]
                if not c:C['缺 '+n]+=1;continue
                M=np.eye(4);M[:3,:3]=euler(g('rotate','0 0 0'))*g('scale','1 1 1');M[:3,3]=g('translate','0 0 0')
                z=sum(map(len,VV))
                try:add(c[0],[c[0]+'.TEX',root+'TEXTURES_COLOR.TEX'],M)
                except Exception as x:C[f'錯 {n} {type(x).__name__} {x}']+=1
                t=s.pc.setdefault(n,[0,0]);t[0]+=1;t[1]+=sum(map(len,VV))-z
            if log:print('道具',dict(C))
        if seats:
            import 座椅;R=座椅.rows(code);F=np.zeros((len(R['n']),3));d=R['d'].astype(float);p=R['p'].astype(float);L=np.linalg.norm(d,axis=1,keepdims=True);u=d/np.maximum(L,1e-6);F=np.stack([-u[:,2],0*u[:,0],u[:,0]],1);q=np.array([0,0,-40.])-p;F*=np.sign((F*q).sum(1,keepdims=True)+1e-9);s.rows=R;s.fwd=F
            U=np.array([0,1.,0]);a=p-d*.5;b=p+d*(R['n'][:,None]-.5);n=R['n'].astype(float)
            for k in set(R['chair'].tolist()):
                w=R['chair']==k;ix['椅',k]=len(s.mats);s.img.append(座椅.tile(座椅.color(code,k)));s.mats.append([len(s.img)-1,-1,1,0]);s.names.append(f'椅|{k}');s.tn.append(f'chair{k}')
                for lo,hi,nn,v0,v1 in((-F*.55+U*1.25,-F*.85+U*2.75,F,.5,.02),(F*.75+U*1.35,-F*.55+U*1.25,U,.98,.52)):
                    nn=np.broadcast_to(nn,p.shape);A=np.zeros((w.sum(),6,12),'<f4')
                    for e,(P_,o,uu,vv) in enumerate(((a,lo,0,v0),(b,lo,1,v0),(b,hi,1,v1),(a,lo,0,v0),(b,hi,1,v1),(a,hi,0,v1))):A[:,e,:3]=((P_+o)[w]-[0,0,HOME])*FT;A[:,e,3:6]=nn[w];A[:,e,6]=uu*n[w];A[:,e,7]=vv
                    A=A.reshape(-1,3,12);VV.append(A);MT.append(np.full(len(A),ix['椅',k],'<i4'))
        s.V=np.concatenate(VV);s.mt=np.concatenate(MT);s.mats=np.array(s.mats,'<i4');s.pack()
        if log:print(code,'三角形 主體',s.main,'含道具',len(s.V),'材質',len(s.mats),'有問題',len(s.bad),s.bad[:6])
    def layer(s,m,i):
        q=m['fl'][i] if m['fl'] is not None else None;L=[x for x in m['lay'] if x];
        if not L:return ''
        a=m.setdefault('_g',s.groups(m));return a.get(i,'')
    def groups(s,m):
        return {i:m['lay'][g] for g,(o,n) in enumerate(m['G']) for i in range(o,o+n) if g<len(m['lay'])}
    def pack(s):
        s.keep=[];s.T=(SC.Tex*len(s.img))()
        for i,a in enumerate(s.img):
            q=SC.mips(np.ascontiguousarray(a));b=np.concatenate([z.reshape(-1) for z in q]).astype(np.uint8);s.keep.append(b);s.T[i]=SC.Tex(b.ctypes.data,a.shape[1],a.shape[0],len(q))
    def render(s,c,t,f,W=960,H=540,L=None,**k):return SC.Scene.render(s,c,t,f,W,H,L={**dict(amb=.72,sun=.62,dir=(.35,.8,.5),col=(1,1,.97),fog=1100.,fogc=(170,195,220),top=(70,130,205),bot=(190,215,235)),**(L or {})},**k)
