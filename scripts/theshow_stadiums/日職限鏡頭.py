"""python 日職限鏡頭.py 查 球場… → $Z/jpc_球場.pkl：改過的鏡頭要縮回幾成，才不會在日職原版球場比原廠更被擋
python 日職限鏡頭.py 寫 → 套用到 輸出/鏡頭（不動日職球場檔案）"""
import sys,os,glob,pickle,struct,numpy as np;m=sys.argv[1];cs=sys.argv[2:];sys.argv=['x'];import 上場鏡頭 as U,rdblib
from concurrent.futures import ThreadPoolExecutor
Z=os.environ['Z'];AL=(1.,.7,.45,.2,0.);A,B=U.cams(False),U.cams(True);ch=[k for k in A if not np.array_equal(A[k],B[k])];mix=lambda k,a:(A[k]*(1-a)+B[k]*a).astype('<f4')
if m=='查':
    ri=rdblib.RdiIndex();_o=open;SP=dict(TOKYO='TK',JINGU='JG',YOKOHAMA='YK',NAGOYA='NG',KOSHIEN='KS',HIROSHIMA='HR',MIYAGI='MY',SEIBU='SB',CHIBA='CB',OSAKA='OS',FUKUOKA='FK')
    class R:
        def __init__(s,b):s.b=b
        def read(s):return s.b
    for c in cs:
        d=ri.read_chk(f'D{c}.CHK')[1];s=ri.read_chk('SPECT%s.CHK'%SP.get(c,'JG'))[1];U.open=lambda p,m='r':R(s if 'SPECT_' in p else d);G=U.geom(c);U.open=_o
        T,sk,mt,nm=G;w=~np.array([bool(__import__('re').search('nozomi|train|sakura_d|mizuho',x)) for x in nm])[mt];G=(np.ascontiguousarray(T[w]),np.ascontiguousarray(sk[w]),mt[w],nm)   # 廣島的列車模型停在原點，遊戲中在場外跑
        def f(k):
            F=A[k];js=[j for j,g in zip(U.frames(F,5),[U.ok(F)[j] for j in U.frames(F,5)]) if g];h=[[U.hit(G,F[j],mir) for mir in(1,-1)] for j in js]
            for a in AL:
                N=mix(k,a)
                if a==0 or all(U.hit(G,N[j],mir)-h[i][q]<=.05 for i,j in enumerate(js) for q,mir in enumerate((1,-1))):return k,a
        with ThreadPoolExecutor(2) as ex:r={k:a for k,a in ex.map(f,ch) if a<1}
        pickle.dump(r,open(f'{Z}/jpc_{c}.pkl','wb'));print(c,len(ch),'要縮',len(r),sorted(r.items(),key=lambda x:x[1])[:6],flush=True)
else:
    M={}
    for p in glob.glob(Z+'/jpc_*.pkl'):
        for k,a in pickle.load(open(p,'rb')).items():M[k]=min(M.get(k,1),a)
    for k,a in M.items():
        f,nm=k.split(':');p=f'{U.H}/輸出/鏡頭/{f}.CHK';b=bytearray(open(p,'rb').read());q=b.find(nm.encode()+b'CAM\0\0');n,=struct.unpack_from('<I',b,q+16);b[q+20:q+20+n*28]=mix(k,a).tobytes();open(p,'wb').write(b)
    print('縮回',len(M),M)
