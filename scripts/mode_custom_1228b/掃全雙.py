"""python 掃全.py CODE i/n：每段 7 格×左右，畫面中央被比人物近的東西擋住的比例"""
import sys,os,re,pickle,time;c_,part=sys.argv[1:3];Z0='/Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b';H='/Volumes/威中Mac/實況野球2026/TheShow球場';os.chdir(H);sys.path[:0]=[H,H+'/../球場預覽',H+'/../libs']
import numpy as np,scene as SC
ST=eval(re.search(r'^ST=(dict\(.*?\))\n',open('裝球場.py').read(),re.M)[1]);B=pickle.load(open(f'{Z0}/cz/{os.environ.get("CAM","B")}.pkl','rb'));i,n=map(int,part.split('/'))
raw=open(f'輸出/D{ST[c_][0]}.CHK','rb').read() if c_ in ST else __import__('rdblib').RdiIndex().read_chk(f'D{c_}.CHK')[1]
S=SC.Scene(raw);S.cu=[False]*len(S.cu);R={};t=time.time();W,h=48,27
for k in sorted(B)[i::n]:
    F=B[k]
    if len(F)<20 or time.time()-t>95:continue
    for m in(1,-1):
        o=[]
        for q in(.02,.15,.3,.45,.6,.8,.97):
            X=F[int((len(F)-1)*q)].astype(float);c=X[:3]/10*[m,1,1];g=X[3:6]/10*[m,1,1];D=np.linalg.norm(g-c)
            if not np.isfinite(X).all() or D<.5 or D>400:o.append(0.);continue
            _,_,idb,zb=S.render(c,g,float(np.clip(X[6],4,75)),W=W,H=h,ss=1,raw=True);z=zb[5:22,12:36];d=idb[5:22,12:36];o.append(float(((d>=0)&(z<min(D*.85,D-.8))).mean()))
        R[k,m]=o
pickle.dump(R,open(f'{Z0}/cz/nc_{c_}_{i}.pkl','wb'));print(c_,i,len(R),round(time.time()-t),flush=True)
