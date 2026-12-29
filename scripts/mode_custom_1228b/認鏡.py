import sys,os,pickle,re,time;Z0='/Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b';os.environ.setdefault('Z',Z0+'/cz');H='/Volumes/威中Mac/實況野球2026/TheShow球場'
import numpy as np
if not os.path.exists(Z0+'/cz/sig.pkl'):
    os.chdir(H);sys.path[:0]=[H,H+'/../球場預覽',H+'/../libs'];a=sys.argv;sys.argv=['x','無'];from 轉鏡頭 import A,B
    S={}
    for k,F in B.items():
        F=np.asarray(F,'<f4')
        for j in(len(F)//3,len(F)*2//3):S.setdefault(F[j,:3].tobytes(),set()).add(k)
    pickle.dump(S,open(Z0+'/cz/sig.pkl','wb'));pickle.dump({k:np.asarray(v,'<f4') for k,v in B.items()},open(Z0+'/cz/B.pkl','wb'));pickle.dump({k:np.asarray(v,'<f4') for k,v in A.items()},open(Z0+'/cz/A.pkl','wb'));print('特徵',len(S),len(B))
os.chdir(Z0);sys.path.insert(0,Z0)
S=pickle.load(open('cz/sig.pkl','rb'));I=np.array([np.frombuffer(s,'<u4') for s in S]);keys=list(S);o=np.argsort(I[:,0]);I0=I[o]
import mem;t=time.time();hit={}
for a,z,p in mem.regs():
    if z<0x4000 or z>0x20000000 or not p&2 or a<0x7000000000 or time.time()-t>40:continue
    for q in range(0,z,1<<24):
        try:d=np.frombuffer(mem.rd(a+q,min(1<<24,z-q)//4*4),'<u4')
        except Exception:break
        if not d.any():continue
        x=np.searchsorted(I0[:,0],d[:-2]);x[x==len(I0)]=0;w=np.flatnonzero((I0[x,0]==d[:-2])&(d[:-2]!=0))
        for e in w:
            y=x[e]
            while y<len(I0) and I0[y,0]==d[e]:
                if I0[y,1]==d[e+1] and I0[y,2]==d[e+2]:
                    for k in S[keys[o[y]]]:hit[k]=hit.get(k,0)+1
                y+=1
print(round(time.time()-t,1),'秒',hit)
