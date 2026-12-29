exec(open('base.py').read())
import numpy as np,pickle,sys
i0,n0=int(sys.argv[1]),int(sys.argv[2]);OUT={}
for e in [e for e in E if e[2]<30000000][i0::n0]:
    try:b=rd0(e)
    except Exception:continue
    if len(b)<448:continue
    d=np.frombuffer(b,'<f4',len(b)//4);u=np.frombuffer(b,'<u4',len(b)//4);n=len(d)-28*4
    if n<=0:continue
    k=np.ones(n,bool)
    for q in range(4):k&=u[13*4+q:13*4+q+n]==u[14*4+q:14*4+q+n]
    with np.errstate(all='ignore'):
        for q in range(0,13):
            for c,l in((0,2000),(1,400),(2,2000),(3,361)):
                v=d[q*4+c:q*4+c+n];k&=(np.abs(v)<=l)&((v==0)|(np.abs(v)>1e-3))
        for q in range(0,6):k&=(u[q*4:q*4+n]!=u[q*4+4:q*4+4+n])|(u[q*4+2:q*4+2+n]!=u[q*4+6:q*4+6+n])
    w=np.flatnonzero(k);o=[]
    for a in w:
        r=d[a:a+112].reshape(28,4)
        if not np.isfinite(r).all() or np.abs(r).max()>4000 or (np.abs(r)[r!=0]<1e-3).any():continue
        if len({tuple(x) for x in r[:13].tolist()})<8 or np.abs(r[:26,3]).max()>360 or np.abs(r[:26,1]).max()>400:continue
        if np.abs(r[:26,0]).max()<30 and np.abs(r[:26,2]).max()<30:continue
        o.append(int(a)*4)
    if o:OUT[e[0]]=o
pickle.dump(OUT,open(f'cz/tc{i0}.pkl','wb'));print({k:len(v) for k,v in OUT.items()})
