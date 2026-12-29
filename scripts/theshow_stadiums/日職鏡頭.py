"""python 日職鏡頭.py 球場…  改過的上場鏡頭在日職原版球場裡，會不會比原廠鏡頭更被擋（唯讀，不動日職球場）"""
import sys,numpy as np;cs=sys.argv[1:];sys.argv=['x'];import 上場鏡頭 as U,rdblib
from concurrent.futures import ThreadPoolExecutor
ri=rdblib.RdiIndex();A,B=U.cams(False),U.cams(True);ch=[k for k in A if not np.array_equal(A[k],B[k])]
_o=open
for c in cs:
    import builtins
    d=ri.read_chk(f'D{c}.CHK')[1];q=dict(TOKYO='TK',JINGU='JG',YOKOHAMA='YH',NAGOYA='NG',KOSHIEN='KS',HIROSHIMA='HR',SAPPORO='SP',HOKKAIDO='ES',MIYAGI='MY',SEIBU='SB',CHIBA='CB',OSAKA='OS',FUKUOKA='FK')[c];q=q if f'SPECT{q}.CHK' in ri.name_to_idx else {'TOKYO':'TD','YOKOHAMA':'YK','SAPPORO':'ES','SEIBU':'SE'}.get(c,'JG');s=ri.read_chk(f'SPECT{q}.CHK' if f'SPECT{q}.CHK' in ri.name_to_idx else 'SPECTJG.CHK')[1];print(c,q)
    class R:
        def __init__(s_,b):s_.b=b
        def read(s_):return s_.b
    U.open=lambda p,m='r':R(s if 'SPECT_' in p else d);G=U.geom(c);U.open=_o
    def f(k):
        w=(0,0,0)
        F,N=A[k],B[k];js=U.frames(F,5);g=U.ok(F)
        for i,j in enumerate(js):
            if g[j]:
                for mir in(1,-1):
                    a,b=U.hit(G,F[j],mir),U.hit(G,N[j],mir)
                    if b-a>w[0]:w=(round(b-a,3),round(a,3),round(b,3))
        return k,w
    with ThreadPoolExecutor(2) as ex:r=[x for x in ex.map(f,ch) if x[1][0]>.05]
    print(c,'改過的鏡頭',len(ch),'變差超過5%',len(r),sorted(r,key=lambda x:-x[1][0]),flush=True)
