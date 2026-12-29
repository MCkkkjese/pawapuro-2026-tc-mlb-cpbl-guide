"""改過的共用過場鏡頭在日職 12 座：原本 vs 改後被擋比例（遵守背面不畫）"""
import sys,pickle,os,numpy as np;sys.path[:0]=['.','../libs','../球場預覽','../球場工具v2'];import scene as SC,gds
from concurrent.futures import ProcessPoolExecutor
import 過場檢查 as Q;from 修過場鏡頭 import ok
Z=os.environ['Z'];D=pickle.load(open(Q.CD+'/cams.pkl','rb'));N=pickle.load(open(Z+'/newcams2.pkl','rb'))
def blk(s,c,t,fov):
    d=np.linalg.norm(np.subtract(c,t));_,_,a,z=s.render(c,t,max(5,min(fov,80)),64,36,ss=1,raw=True);return float(((a>=0)&(z<d*.75))[6:30,16:48].mean())
def f(n):
    s=SC.Scene(gds.raw(n+'.CHK',0));o=[]
    for k in N:
        A,B=D[k],N[k];w=[0,0]
        for j in np.linspace(0,len(A)-1,min(len(A),7)).astype(int):
            if not ok(A[j:j+1])[0]:continue
            for i,F in enumerate((A,B)):
                for m in(1,-1):
                    c,t=F[j,:3]/10*[m,1,1],F[j,3:6]/10*[m,1,1];w[i]=max(w[i],blk(s,c,t,F[j,6]))
        o.append((k,round(w[0],2),round(w[1],2)))
    return n,o
if __name__=='__main__':
    with ProcessPoolExecutor(5) as e:
        for n,o in e.map(f,['DKOSHIEN','DNAGOYA','DOSAKA','DSEIBU','DCHIBA','DTOKYO','DJINGU','DHIROSHIMA','DYOKOHAMA','DMIYAGI','DHOKKAIDO']):
            print(n,'原本擋',sum(a>.15 for _,a,b in o),'改後擋',sum(b>.15 for _,a,b in o),'變差的',[x for x in o if x[2]>x[1]+.1][:9],flush=True)
