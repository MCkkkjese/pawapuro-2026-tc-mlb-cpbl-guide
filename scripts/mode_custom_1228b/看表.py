exec(open('base.py').read())
import numpy as np,pickle
VAL=[0,1,2,3,4,5,6,7,8,9,10,11,12]
def tabs(b):
    d=np.frombuffer(b,'<f4',len(b)//4);u=np.frombuffer(b,'<u4',len(b)//4);o=[]
    for a in range(0,len(d)-26*4):
        if not(u[a+52:a+56]==u[a+56:a+60]).all():continue
        r=d[a:a+min(112,len(d)-a)].reshape(-1,4) if len(d)-a>=112 else d[a:a+104].reshape(-1,4)
        q=r[:26]
        if not np.isfinite(q).all() or np.abs(q[:,[0,2]]).max()>2500 or np.abs(q[:,1]).max()>400 or np.abs(q[:,3]).max()>361:continue
        if ((q!=0)&(np.abs(q)<1e-3)).any() or len({tuple(x) for x in q[:13].tolist()})<8:continue
        o.append((a*4,r))
    return o
if __name__=='__main__':
    T={}
    for e in E:
        if re.match('DI[A-Z]',e[0]):
            try:b=rd0(e)
            except Exception:continue
            t=tabs(b)
            if t:
                T[e[0]]=t;open('cz/'+e[0],'wb').write(b);pr=None;print(e[0],len(b),len(t))
                for o,r in t:
                    k=r[:26].tobytes();s=''if k!=pr else ' 同上'
                    print('  ',hex(o),s or [tuple(int(round(v)) for v in r[i]) for i in(0,1,2,6,13,15,16)]);pr=k
    pickle.dump(T,open('cz/tabs.pkl','wb'))
