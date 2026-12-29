"""python 切鏡.py 掃 i/n → 每支過場拆成一段段切鏡，量 25 座大聯盟球場每段被擋多少（$Z/cut_i.pkl）
python 切鏡.py 找 i/n → 對被擋的段落找新位置（繞人物轉、抬高、推近、往場內移），日職 12 座不可比原廠差（$Z/fix_i.pkl）
python 切鏡.py 寫 → 套到 輸出/鏡頭
分數＝被擋比例 .4＋貼在鏡頭前 2.5 公尺內的雜物比例；人物站位本身在看台裡的段落擋住人無法避免，但至少不讓鏡頭塞在看台裡"""
import sys,os,glob,pickle,struct,numpy as np;m=sys.argv[1];ar=sys.argv[2:];sys.argv=['x','無'];from 轉鏡頭 import A,B,JP,U,Z,turn;L=U.L
def segs(F):
    if len(F)<2:return [(0,len(F))]
    d=np.linalg.norm(np.diff(F[:,:3],axis=0),axis=1)/10;t=np.linalg.norm(np.diff(F[:,3:6],axis=0),axis=1)/10;v=np.abs(np.diff(F[:,6]));c=np.flatnonzero((d>1.2)|(t>2.5)|(v>6))+1;e=[0,*c.tolist(),len(F)];return [(a,b) for a,b in zip(e,e[1:]) if b>a]
def cell(T,s=8.):   # 平面格子，只拿鏡頭附近的三角形
    lo=np.floor(T[:,:,[0,2]].min(1)/s).astype(int);hi=np.floor(T[:,:,[0,2]].max(1)/s).astype(int);return lo,hi
class Geo:
    def __init__(s,c):z=np.load(f'{Z}/geo/{c}.npz');s.T,s.sk=z['T'],z['sk'];s.lo,s.hi=s.T.min(1),s.T.max(1)
    def box(s,a,b):w=((s.lo<b)&(s.hi>a)).all(1);return np.ascontiguousarray(s.T[w]),np.ascontiguousarray(s.sk[w])
def hit(G,F,mir,W=40,Hh=22):
    T,sk=G
    if not len(T):return 0.,0.
    c=F[:3].astype(float)/10*(mir,1,1);t=F[3:6].astype(float)/10*(mir,1,1);f=t-c;d=np.linalg.norm(f)
    if d<.3:return 0.,0.
    f/=d;r=np.cross(f,[0,1,0]);r/=max(np.linalg.norm(r),1e-9);R=np.ascontiguousarray(np.stack([r,np.cross(r,f),f]),'<f4');c=np.ascontiguousarray(c,'<f4');i=np.empty((Hh,W),'<i4');z=np.empty((Hh,W),'<f4');L.ras2(T.ctypes.data,len(T),sk.ctypes.data,c.ctypes.data,R.ctypes.data,Hh/2/np.tan(np.radians(float(np.clip(F[6],4,75)))/2),W,Hh,0,i.ctypes.data,z.ctypes.data);h=i>=0
    return float((h&(z<max(d-1.5,d*.9))).mean()),float((h&(z<min(2.5,d*.85))).mean())
sc=lambda h:.4*h[0]+h[1]
def pick(a,b):return sorted({a+(b-a)//8,a+(b-a)//2,b-1-(b-a)//8})
def span(F,js,mir,pad=3.):
    q=np.concatenate([F[js][:,:3],F[js][:,3:6]])/10*(mir,1,1);return q.min(0)-pad,q.max(0)+pad
def alt(N,a,b):
    """候選：(參數, 新的段落影格)"""
    S=N[a:b];o=[]
    for y in(0,12,-12,25,-25,40,-40,60,-60,90,-90,125,-125,180):
        for p in(0,10,22,40):
            for k in(1,.7,.5,.35):
                if k<1 and np.linalg.norm(S[0,:3]-S[0,3:6])/10*k<2.:continue
                o.append(((y,p,k,0),abs(y)/1200+p/1500+(1-k)*.03,turn(S,y,p,k)))
    c=S[:,:3].mean(0);q=np.array([0,c[1],-190.])-c;q[1]=0;q/=np.linalg.norm(q)   # 整段（鏡頭＋視點）往投手丘方向平移
    for s in(15,30,50,80,120):
        for y in(0,40,-40,90,-90,180):G=turn(S,y,0,1);G[:,:3]+=q*s;G[:,3:6]+=q*s;o.append(((y,0,1,s),.05+s/1500+abs(y)/1200,G.astype('<f4')))
    o.sort(key=lambda x:x[1]);return o
if m=='掃':
    i,n=map(int,ar[0].split('/'));mlb=[c for c in sorted(os.path.basename(f)[:-4] for f in glob.glob(Z+'/geo/*.npz')) if c not in JP][i::n];R={}
    J=[(k,a,b,[j for j in pick(a,b) if U.ok(F[j:j+1])[0]]) for k,F in B.items() for a,b in segs(F) if b-a>8];J=[x for x in J if x[3]];print(len(B),'支',len(J),'段',flush=True)
    for c in mlb:
        g=Geo(c);bad=0
        for k,a,b,js in J:
            F=B[k];w=0
            for mir in(1,-1):
                G=g.box(*span(F,js,mir))
                if len(G[0]):w=max([w]+[sc(hit(G,F[j],mir)) for j in js])
            if w>.04:R[k,a,b,c]=w;bad+=w>.15
        print(c,'明顯被擋的段',bad,flush=True)
    pickle.dump(R,open(f'{Z}/cut_{i}.pkl','wb'))
elif m=='找':
    i,n=map(int,ar[0].split('/'));R={}
    for p in glob.glob(Z+'/cut_?.pkl'):R.update(pickle.load(open(p,'rb')))
    S={}
    for (k,a,b,c),w in R.items():S.setdefault((k,a,b),{})[c]=w
    S={q:v for q,v in S.items() if max(v.values())>.15};uq={}
    for q in S:uq.setdefault(B[q[0]][q[1]:q[2]].tobytes(),[]).append(q)
    Q=sorted(uq.values(),key=lambda x:-sum(S[x[0]].values()))[i::n];GE={os.path.basename(f)[:-4]:Geo(os.path.basename(f)[:-4]) for f in glob.glob(Z+'/geo/*.npz')};O={};print('段',len(Q),flush=True)
    for L_ in Q:
        k,a,b=L_[0];N=B[k];js=[j-a for j in pick(a,b)];C=alt(N,a,b);al=np.concatenate([g[js] for _,_,g in C]+[A[k][a:b][js]]);sub={}
        for c in GE:
            for mir in(1,-1):sub[c,mir]=GE[c].box(*span(al,slice(None),mir,1.))
        f=lambda G,c:max(sc(hit(sub[c,mir],G[j],mir)) for mir in(1,-1) for j in js)
        o0={c:f(A[k][a:b],c) for c in JP};mlb=sorted((c for c in GE if c not in JP),key=lambda c:-S[k,a,b].get(c,0));w0=sum(S[k,a,b].values())/25;best=(w0+.0,None,None,max(S[k,a,b].values()));mx=lambda G,c:max(0,f(G,c)-o0[c]-.03)
        for q,pn,G in C:
            if pn>=best[0]:break
            t=0;h=0
            for c in mlb:
                v=f(G,c);t+=v/25;h=max(h,v)
                if t+pn>=best[0]:break
            else:
                j=max(mx(G,c) for c in JP)
                if t+pn+3*j<best[0]:best=(t+pn+3*j,q,G,h)
        print(k,(a,b),'同段',len(L_),'平均',round(w0,2),'最糟',round(max(S[k,a,b].values()),2),'→',round(best[0],2),'最糟',round(best[3],2),best[1],flush=True)
        if best[1]:
            for q in L_:O[q]=best[2]
        pickle.dump(O,open(f'{Z}/fix_{i}.pkl','wb'))
else:
    import rdblib;ri=rdblib.RdiIndex();O={}
    for p in glob.glob(Z+'/fix_?.pkl'):O.update(pickle.load(open(p,'rb')))
    by={}
    for (k,a,b),G in O.items():by.setdefault(k.split(':')[0],[]).append((k.split(':')[1],a,b,G))
    for f,q_ in sorted(by.items()):
        p=f'{U.H}/輸出/鏡頭/{f}.CHK';d=bytearray(open(p,'rb').read() if os.path.exists(p) else ri.read_chk(f+'.CHK')[1]);n0=len(d)
        for nm,a,b,G in q_:
            q=d.find(nm.encode()+b'CAM\0\0');n,=struct.unpack_from('<I',d,q+16);assert b<=n and np.array_equal(np.frombuffer(bytes(d),'<f4',n*7,q+20).reshape(n,7),B[f+':'+nm]) or len([x for x in q_ if x[0]==nm])>1;d[q+20+a*28:q+20+b*28]=np.ascontiguousarray(G,'<f4').tobytes()
        assert len(d)==n0;open(p,'wb').write(d)
    print('改',len(O),'段',len(by),'檔；鏡頭檔共',len(glob.glob(U.H+'/輸出/鏡頭/*.CHK')))
