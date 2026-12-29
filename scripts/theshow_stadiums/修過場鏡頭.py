"""python 修過場鏡頭.py 量 CODE...   → $Z/kk_CODE.pkl：每支鏡頭每個取樣影格要往人物推近到幾倍距離才不被擋
python 修過場鏡頭.py 寫            → 合併全部球場，輸出改好的鏡頭檔到 輸出/鏡頭/，並列出清單
推近時同步放大視角，人物在畫面上的大小不變。"""
import sys,os,pickle,struct,numpy as np;from 過場檢查 import *
from concurrent.futures import ThreadPoolExecutor
K=(1,.92,.84,.76,.68,.6,.52,.45,.38,.32,.26,.2,.15,.11)
def dolly(F,k):
    G=F.astype(float).copy();k=np.broadcast_to(np.asarray(k,float),len(F));G[:,:3]=F[:,3:6]+(F[:,:3]-F[:,3:6])*k[:,None];w=np.degrees(2*np.arctan(np.tan(np.radians(F[:,6])/2)/k));G[:,6]=np.where(k<.999,np.maximum(F[:,6],np.minimum(w,58)),F[:,6]);return G
def ok(F):
    c,t=F[:,:3]/10,F[:,3:6]/10;return (np.hypot(t[:,0],t[:,2])<75)&(t[:,1]<8)&((np.linalg.norm(c-t,axis=1)<60)|(np.hypot(t[:,0],t[:,2])<25)&(F[:,6]<16))   # 長鏡頭拍人（BTLPNOR 從本壘後 74 公尺）也算
if __name__=='__main__':
    D=pickle.load(open(CD+'/cams.pkl','rb'));Z=os.environ['Z']
    if sys.argv[1]=='驗':   # 用改好的鏡頭重測
        N=pickle.load(open(Z+'/newcams.pkl','rb'))
        for c in sys.argv[2:]:
            T,mt,n,tn=geom(c)
            def f(k):
                w=[0,0]
                for i,F in enumerate((D[k],N[k])):
                    js=[j for j in frames(F,13) if ok(D[k][j:j+1])[0]]
                    for m in(1,-1):w[i]=max([w[i]]+[r[0] for r in bad(T,F,m,js)])
                return k,w
            with ThreadPoolExecutor(4) as ex:R=list(ex.map(f,N))
            print(c,'修前擋>5%',sum(r[1][0]>.05 for r in R),'→ 修後',sum(r[1][1]>.05 for r in R),[(r[0],round(r[1][1],2)) for r in R if r[1][1]>.05][:8],flush=True)
    elif sys.argv[1]=='量':
        for c in sys.argv[2:]:
            T,mt,n,tn=geom(c);KS=[k for k in D if not SKIP.match(k)]
            def f(k):
                F=D[k];js=frames(F,9);g=ok(F);out=np.ones(len(js));w0=0
                for m in(1,-1):
                    for i,(j,r) in enumerate(zip(js,bad(T,F,m,js))):
                        if not g[j] or r[0]<=.02:continue
                        w0=max(w0,r[0]);q=next((k_ for k_ in K[1:] if bad(T,dolly(F[j:j+1],k_),m,[0])[0][0]<=.02),K[-1]);out[i]=min(out[i],q)
                return k,out,round(w0,3)
            with ThreadPoolExecutor(4) as ex:R=[r for r in ex.map(f,KS) if r[2]>.02]
            pickle.dump(R,open(f'{Z}/kk_{c}.pkl','wb'));print(c,'需要修的鏡頭',len(R),flush=True)
    else:
        import rdblib,glob;ri=rdblib.RdiIndex();M={};os.makedirs(H+'/輸出/鏡頭',exist_ok=True)
        for p in glob.glob(Z+'/kk_*.pkl'):
            for k,o,w in pickle.load(open(p,'rb')):M[k]=np.minimum(M.get(k,1.),o)
        by={}
        for k,o in M.items():by.setdefault(k.split(':')[0],{})[k.split(':')[1]]=o
        new={}
        for f,cs in by.items():
            b=bytearray(ri.read_chk(f+'.CHK')[1])
            for nm,o in cs.items():
                q=b.find(nm.encode()+b'CAM\0\0');assert q>=0,(f,nm);n,=struct.unpack_from('<I',b,q+16);F=np.frombuffer(bytes(b),'<f4',n*7,q+20).reshape(n,7);k=f+':'+nm;assert np.array_equal(F,D[k]),k
                js=frames(F,9);r=np.array([o[max(0,i-1):i+2].min() for i in range(len(o))]);r=np.full(len(r),r.min()) if n<30 or np.ptp(r)<.15 else r;G=dolly(F,np.interp(np.arange(n),js,r)).astype('<f4');b[q+20:q+20+n*28]=G.tobytes();new[k]=G
            open(f'{H}/輸出/鏡頭/{f}.CHK','wb').write(b)
        pickle.dump(new,open(Z+'/newcams.pkl','wb'));print('改好鏡頭檔',len(by),'鏡頭',len(new));print(' '.join(f'{k}×{M[k].min():.2f}' for k in sorted(M)))
