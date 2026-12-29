"""python 過場檢查.py CODE...  所有過場鏡頭（含左右鏡射）放進新球場，量鏡頭和人物之間被看台／觀眾／護欄擋住的比例 → $Z/cs_CODE.pkl"""
import sys,os,re,pickle,ctypes,numpy as np;H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H,H+'/../球場預覽'];CD=H+'/../球場工具v2/鏡頭檢查_1222'
import scene as SC;from concurrent.futures import ThreadPoolExecutor
L=ctypes.CDLL(CD+'/ras.dylib');vp=ctypes.c_void_p;L.ras.argtypes=[vp,ctypes.c_int,vp,vp,vp,ctypes.c_float,ctypes.c_int,ctypes.c_int,ctypes.c_int,vp,vp]
SKIP=re.compile('^(PBF[3-6]|PBFF|PBFV|PBFW|PBFLB|PBSLAPR|PBSLAND|GSF|PTF|PTS|HRBE[A-Z]|HRBEN|BTL|CPO|CPPAR|CPSING|CPBEN|CPT|FIREW|HI|CI|ASK|AUD|BAL|PBCDS|CRPIRO|CRBURN|CTBENO|CHBENOU|PBTROPH)')
def ras(T,c,t,fov,W=48,Hh=27):
    f=t-c;f/=np.linalg.norm(f);r=np.cross(f,[0,1,0]);r/=max(np.linalg.norm(r),1e-9);R=np.ascontiguousarray(np.stack([r,np.cross(r,f),f]),'<f4');c=np.ascontiguousarray(c,'<f4');i=np.empty((Hh,W),'<i4');z=np.empty((Hh,W),'<f4');L.ras(T.ctypes.data,len(T),None,c.ctypes.data,R.ctypes.data,Hh/2/np.tan(np.radians(fov)/2),W,Hh,0,i.ctypes.data,z.ctypes.data);return i,z
def geom(c,k='D'):
    import 造球場 as M;st='KOBE' if c=='BOS' else M.P[c][0];k='N' if c=='ARZ' else k;s=SC.Scene(open(f'{H}/輸出/{k}{st}.CHK','rb').read(),open(f'{H}/輸出/SPECT_{st}.CHK','rb').read());V=s.V[...,:3].astype('<f4');mt=s.mt;n=np.array(s.names+['?'],object);t=np.array(s.tn+['?'],object)
    d=np.hypot(V[...,0],V[...,2]).min(1);k_=(d<110);g=np.array(['_p01_' in x for x in s.names]);k_&=~g[mt];V,mt=V[k_],mt[k_];nn=np.cross(V[:,1]-V[:,0],V[:,2]-V[:,0]);fl=(np.abs(nn[:,1])>.7*np.linalg.norm(nn,axis=1))&(V[...,1].max(1)<.6);keep=~fl;return np.ascontiguousarray(V[keep]),mt[keep],n,t
def frames(F,m=7):return np.unique(np.linspace(0,len(F)-1,m).astype(int))
def bad(T,F,mir,js,fk=None):
    o=[]
    for j in js:
        c=F[j,:3].astype(float)/10*(mir,1,1);t=F[j,3:6].astype(float)/10*(mir,1,1);fov=float(np.clip(F[j,6],4,75));d=np.linalg.norm(t-c)
        if d<1:o.append((0,None));continue
        lim=d*.92 if np.hypot(t[0],t[2])<75 and t[1]<8 else min(d*.92,12);i,z=ras(T,c,t,fov);b=(i>=0)&(z<lim);o.append((float(b.mean()),i[b]))
    return o
if __name__=='__main__':
    D=pickle.load(open(CD+'/cams.pkl','rb'));KS=[k for k in D if not SKIP.match(k)]
    for c in sys.argv[1:]:
        T,mt,n,tn=geom(c)
        def f(a):
            k,mir=a;F=D[k];r=bad(T,F,mir,frames(F));w=max(range(len(r)),key=lambda q:r[q][0]);v,i=r[w];nm=''
            if v>.02:u=np.bincount(mt[i],minlength=len(n));q=u.argmax();nm=(n[q][-26:]+' '+tn[q][8:30])
            return k,mir,round(v,3),w,nm
        with ThreadPoolExecutor(4) as ex:R=list(ex.map(f,[(k,m) for k in KS for m in(1,-1)]))
        pickle.dump(R,open(os.environ['Z']+f'/cs_{c}.pkl','wb'));b=[r for r in R if r[2]>.03];print(c,'三角',len(T),'鏡頭',len(R),'擋>3%',len(b),'>30%',sum(r[2]>.3 for r in b),flush=True)
