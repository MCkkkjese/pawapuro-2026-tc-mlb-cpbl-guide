"""python 上場鏡頭.py 量 CODE…  → $Z/up_CODE.pkl：打者上場、特寫等全部鏡頭（以前整批略過的也算），需要往人物推近到幾倍才不被看台／觀眾擋住（背面不畫的面不算）
python 上場鏡頭.py 寫  → 合併，輸出到 輸出/鏡頭/（沿用已修好的檔再推近；同步放大視角，人物大小不變）
python 上場鏡頭.py 驗 CODE…  → 用改好的鏡頭重測"""
import sys,os,re,glob,pickle,struct,ctypes,numpy as np;from concurrent.futures import ThreadPoolExecutor
from 過場檢查 import H,CD,SC,frames;from 修過場鏡頭 import dolly,ok
L=ctypes.CDLL(H+'/ras2.dylib');vp=ctypes.c_void_p;L.ras2.argtypes=[vp,ctypes.c_int,vp,vp,vp,ctypes.c_float,ctypes.c_int,ctypes.c_int,ctypes.c_int,vp,vp];K=(.92,.84,.76,.68,.6,.52,.45,.38,.32,.26,.2,.15,.11);Z=os.environ['Z'];LIM=.05
def cams(new=True):
    D=pickle.load(open(CD+'/cams.pkl','rb'))
    for p in glob.glob(os.environ.get('CAMDIR',H+'/輸出/鏡頭')+'/*.CHK') if new else []:
        f=os.path.basename(p)[:-4];b=open(p,'rb').read()
        for k in D:
            if k.startswith(f+':'):q=b.find(k.split(':')[1].encode()+b'CAM\0\0');n,=struct.unpack_from('<I',b,q+16);D[k]=np.frombuffer(b,'<f4',n*7,q+20).reshape(n,7)
    return {k:v for k,v in D.items() if len(v) and not re.match('CFBACKFC|AUD|CISKY|CPSING',k)}
def geom(st):
    s=SC.Scene(open(f'{H}/輸出/D{st}.CHK','rb').read(),open(f'{H}/輸出/SPECT_{st}.CHK','rb').read());V=s.V[...,:3].astype('<f4');mt=s.mt;V=V.reshape(-1,3,3);k=(np.hypot(V[...,0],V[...,2]).min(1)<110)&~np.array(['_p01_' in x for x in s.names])[mt];V,mt=V[k],mt[k];nn=np.cross(V[:,1]-V[:,0],V[:,2]-V[:,0]);fl=(np.abs(nn[:,1])>.7*np.linalg.norm(nn,axis=1))&(V[...,1].max(1)<.6);V,mt=V[~fl],mt[~fl];cu=np.array(s.cu+[False]*(len(s.names)-len(s.cu)))[mt];nm=np.array(s.names,object)
    return np.ascontiguousarray(V),np.ascontiguousarray(np.where(cu,2,0).astype(np.uint8)),mt,nm
def hit(G,F,mir,W=48,Hh=27):
    T,sk,_,_=G;c=F[:3].astype(float)/10*(mir,1,1);t=F[3:6].astype(float)/10*(mir,1,1);f=t-c;d=np.linalg.norm(f)
    if d<1:return 0.
    f/=d;r=np.cross(f,[0,1,0]);r/=max(np.linalg.norm(r),1e-9);R=np.ascontiguousarray(np.stack([r,np.cross(r,f),f]),'<f4');c=np.ascontiguousarray(c,'<f4');i=np.empty((Hh,W),'<i4');z=np.empty((Hh,W),'<f4');L.ras2(T.ctypes.data,len(T),sk.ctypes.data,c.ctypes.data,R.ctypes.data,Hh/2/np.tan(np.radians(float(np.clip(F[6],4,75)))/2),W,Hh,0,i.ctypes.data,z.ctypes.data);return float(((i>=0)&(z<max(d-1.5,d*.9))).mean())
def best(G,F,mir,h):
    """推近倍數：人物距離不小於 3 公尺；全部都擋就取擋最少的（改善不到三成就不動）"""
    d=np.linalg.norm(F[0,:3]-F[0,3:6])/10;b=(h,1.)
    for q in K:
        if d*q<3:break
        v=hit(G,dolly(F,q)[0],mir)
        if v<=.02:return q
        if v<b[0]*.95:b=(v,q)
    return b[1] if b[0]<h*.7 else 1.
def st(c):from 裝球場 import ST;return ST[c][0]
if __name__=='__main__':
    m=sys.argv[1];cs=sys.argv[2:];sys.argv=['x']
    from 裝球場 import ST
    if m in('量','驗'):
        D=cams()
        for c in cs:
            G=geom(ST[c][0])
            def f(k):
                F=D[k];js=frames(F,7);g=ok(F);out=np.ones(len(js));w=0.
                for i,j in enumerate(js):
                    if not g[j]:continue
                    for mir in(1,-1):
                        h=hit(G,F[j],mir)
                        if h<=LIM:continue
                        w=max(w,h)
                        if m=='量':out[i]=min(out[i],best(G,F[j:j+1],mir,h))
                return k,out,round(w,3)
            with ThreadPoolExecutor(3) as ex:R=[r for r in ex.map(f,D) if r[2]>LIM]
            pickle.dump(R,open(f'{Z}/{"up" if m=="量" else "upv"}_{c}.pkl','wb'));print(c,m,'被擋鏡頭',len(R),[(r[0],r[2]) for r in sorted(R,key=lambda r:-r[2])][:6],flush=True)
    elif m=='寫':
        import rdblib;ri=rdblib.RdiIndex();D=cams();M={}
        for p in glob.glob(Z+'/up_*.pkl'):
            for k,o,w in pickle.load(open(p,'rb')):M[k]=np.minimum(M.get(k,1.),o)
        by={}
        for k,o in M.items():
            if o.min()<.999:by.setdefault(k.split(':')[0],{})[k.split(':')[1]]=o
        for f,q_ in sorted(by.items()):
            p=f'{H}/輸出/鏡頭/{f}.CHK';b=bytearray(open(p,'rb').read() if os.path.exists(p) else ri.read_chk(f+'.CHK')[1]);a=len(b);t=[]
            for nm,o in q_.items():
                q=b.find(nm.encode()+b'CAM\0\0');n,=struct.unpack_from('<I',b,q+16);F=np.frombuffer(bytes(b),'<f4',n*7,q+20).reshape(n,7);assert np.array_equal(F,D[f+':'+nm]),f;js=frames(F,7);r=np.array([o[max(0,i-1):i+2].min() for i in range(len(o))]);r=np.full(len(r),r.min()) if n<30 or np.ptp(r)<.15 else r;b[q+20:q+20+n*28]=dolly(F,np.interp(np.arange(n),js,r)).astype('<f4').tobytes();t.append((nm,round(float(r.min()),2)))
            assert len(b)==a;open(p,'wb').write(b);print(f,t,end=' ')
        print('\n改好的鏡頭檔',len(by),'總數',len(glob.glob(H+'/輸出/鏡頭/*.CHK')))
