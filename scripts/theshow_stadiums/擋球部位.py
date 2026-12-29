import sys,re,collections;import 守備鏡頭 as K;from 守備鏡頭 import *
def go(n,src='我們'):
    raw=open(f'{H}/輸出/{n}.CHK','rb').read() if src=='我們' else gds.raw(n+'.CHK',0);sp=open(f'{H}/輸出/SPECT_{n[1:]}.CHK','rb').read() if src=='我們' else gds.raw('SPECT'+src+'.CHK',0)
    g=G(raw,sp);pt=np.array(['觀眾' if c else re.search(r'_(p\d\d)_',x)[1] for x,c in zip(g.names,g.cr)]);keep=~np.isin(pt[g.m],['p02','p06']);g.V=np.ascontiguousarray(g.V[keep]);g.m,g.cu,g.n=g.m[keep],g.cu[keep],g.n[keep];C=collections.Counter();N=0;worst=[]
    for nm,b in cams():
        c,t=(b[0],35,b[2]+53),(b[0],1,b[2]);a=~g.cu|(((np.asarray(c,'f4')-g.V[:,0])*g.n).sum(1)>0);T=np.ascontiguousarray(g.V[a]);mm=g.m[a];i,z=ras(T,c,t,23.);_,zf=ras(g.F,c,t,23.);f=zf<1e8;h=f&(z<zf*.985);N+=1;worst.append((round(float(h.sum()/max(f.sum(),1)),2),nm,round(float(h[41:50,76:85].mean()),2)))
        for q,k in zip(*np.unique(i[h],return_counts=True)):
            v=T[q].mean(0);th=np.degrees(np.arctan2(v[0],-v[2]));r=np.hypot(v[0],v[2]);C[pt[mm[q]],'方位%d~'%(np.floor(th/15)*15),'r%d'%(r//20*20),'高%d'%(v[1]//8*8)]+=k/f.sum()
    print(n,'只看不會藏的部分',sorted(worst,reverse=True)[:6]);print('   ',[(k,round(v/N,3)) for k,v in C.most_common(14)],flush=True)
if __name__=='__main__':
    for n in sys.argv[1:]:go(n)
