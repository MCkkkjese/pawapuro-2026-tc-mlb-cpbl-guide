"""python 畫鏡.py CODE 正則 輸出 [原]：每支鏡頭 左右鏡像 × 5 格 畫出來，並量被擋"""
import sys,os,re,pickle,time;c_,rx,out=sys.argv[1:4];use='A' if len(sys.argv)>4 else 'B';Z0='/Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b';H='/Volumes/威中Mac/實況野球2026/TheShow球場';os.environ['Z']=Z0+'/cz';os.chdir(H);sys.path[:0]=[H,H+'/../球場預覽',H+'/../libs'];sys.argv=['x','無']
import numpy as np,cv2,scene as SC
import importlib.util
ST=eval(re.search(r'^ST=(dict\(.*?\))\n',open('裝球場.py').read(),re.M)[1])
B=pickle.load(open(f'{Z0}/cz/{use}.pkl','rb'));t=time.time();S=SC.Scene(open(f'輸出/D{ST[c_][0]}.CHK','rb').read());print('載入',round(time.time()-t,1),flush=True)
R=[]
for k in sorted(B):
    if not re.match(rx,k):continue
    F=B[k]
    for m in(1,-1):
        o=[]
        for q in(.02,.25,.5,.75,.97):
            X=F[int((len(F)-1)*q)].astype(float);c=X[:3]/10*[m,1,1];g=X[3:6]/10*[m,1,1]
            a=S.render(c,g,float(np.clip(X[6],8,70)),240,135);a=np.array(a[0] if isinstance(a,tuple) else a)[...,::-1].copy();cv2.circle(a,(120,67),4,(0,255,255),1);o.append(a)
        r=np.hstack(o);cv2.putText(r,f'{k} {m:+d} z{F[0,2]/10:.0f} y{F[0,1]/10:.1f}',(4,14),0,.45,(0,0,255),1);R.append(r)
print(len(R),round(time.time()-t,1))
if len(R)%2:R.append(R[0]*0)
cv2.imwrite(f'{Z0}/{out}',np.vstack([np.hstack(R[i:i+2]) for i in range(0,len(R),2)]))
