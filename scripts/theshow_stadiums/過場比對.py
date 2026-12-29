"""python 過場比對.py CODE…  用實際安裝的過場鏡頭，比較「遊戲裡現在的球場」和「輸出/ 新球場」被擋的情形"""
from 過場檢查 import *;import 過場檢查 as Q,gds,造球場 as M
Z=os.environ['Z'];D=pickle.load(open(CD+'/cams.pkl','rb'));N=pickle.load(open(Z+'/newcams2.pkl','rb'));D.update({k:v for k,v in N.items() if not k.startswith('CFBACKFC')});KS=[k for k in D if not SKIP.match(k)];o_=open
def run(c):
    T,mt,n,tn=geom(c)
    with ThreadPoolExecutor(4) as ex:return {a:max(x[0] for x in bad(T,D[a[0]],a[1],frames(D[a[0]]))) for a in [(k,m) for k in KS for m in(1,-1)] for _ in(0,)}
import io
from 裝球場 import ST;G={'SPECT_'+a+'.CHK':'SPECT'+b+'.CHK' for a,b in ST.values()}
for c in sys.argv[1:]:
    new=run(c)
    def op(p,*a,**k):
        p=str(p)
        return io.BytesIO(gds.raw(G.get(os.path.basename(p),os.path.basename(p)),1)) if '/輸出/' in p and p.endswith('.CHK') else o_(p,*a,**k)
    Q.open=op;old=run(c);del Q.open
    f=lambda r:(sum(v>.03 for v in r.values()),sum(v>.3 for v in r.values()));w=sorted(((round(new[k]-old[k],2),k) for k in new if new[k]-old[k]>.05),reverse=True)
    print(c,'現行(>3%,>30%)',f(old),'新',f(new),'變差',len(w),w[:6],flush=True)
