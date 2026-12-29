# 錄局.py 秒 標籤：自動推進比賽，每 1.2 秒留一格；只留「不是一般投打畫面」的
import subprocess,sys,cv2,time,numpy as np
T=float(sys.argv[1]);tag=sys.argv[2];t0=time.time();I=[];i=0;p=None
while time.time()-t0<T:
    subprocess.run(['./s.sh','w0','480'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);a=cv2.imread('w0.jpg')
    if a is None:continue
    x=cv2.resize(a,(300,176));y=x[:,::3].astype(int)
    if (p is None or abs(y-p).mean()>14) and x.mean()>12:cv2.putText(x,'%.0f'%(time.time()-t0),(4,18),0,.5,(0,255,255),2);I.append(x);p=y
    i+=1
    if i%3==0:subprocess.run(['./k.sh',['B','B','A'][i//3%3],'w150'],stdout=subprocess.DEVNULL)
I=I[-96:]
while len(I)%8:I.append(I[0]*0)
cv2.imwrite(tag+'.jpg',np.vstack([np.hstack(I[k:k+8]) for k in range(0,len(I),8)]));print('錄好',len(I))
