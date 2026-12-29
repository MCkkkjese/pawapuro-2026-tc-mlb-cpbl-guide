exec(open('base.py').read())
import numpy as np,pickle,sys
sig=np.array
OUT={}
i0,n0=int(sys.argv[1]),int(sys.argv[2])
S=[e for e in E if e[2]<30000000][i0::n0]
for e in S:
    try:b=rd0(e)
    except Exception:continue
    if len(b)<448:continue
    for off in range(0,16,4):
        d=np.frombuffer(b,'<f4',(len(b)-off)//16*4,off).reshape(-1,4)
        with np.errstate(all='ignore'):
            ok=(d[:,1]==0)&(np.abs(d[:,0])<1500)&(np.abs(d[:,2])<1500)&(np.abs(d[:,0])>=1)&(np.abs(d[:,3])<=360)&(np.abs(d[:,3])>=1)&(d[:,0]==np.round(d[:,0],1))
        # 連續 ≥20
        r=np.r_[0,ok.astype(int),0];g=np.flatnonzero(np.diff(r));
        for a,z in zip(g[::2],g[1::2]):
            if z-a>=20:OUT.setdefault(e[0],[]).append((off+int(a)*16,int(z-a)))
pickle.dump(OUT,open(f'cz/tb{i0}.pkl','wb'))
print({k:len(v) for k,v in OUT.items()})
