import subprocess,sys,cv2,time,numpy as np
T=float(sys.argv[1]);tag=sys.argv[2];t0=time.time();i=0;I=[];last=0;src=open('存鏡2.py').read();exec(src[src.index('def shot'):src.index('def dump')])
while time.time()-t0<T:
    a=shot('w0')
    if a is None or a.shape[0]<270:continue
    if plate(a):
        x=cv2.resize(a,(300,176));cv2.putText(x,'%.0f'%(time.time()-t0),(4,18),0,.6,(0,255,255),2);I.append(x);time.sleep(.3)
    else:subprocess.run(['./k.sh',['B','B','A'][i%3],'w250'],stdout=subprocess.DEVNULL);i+=1
print(len(I));I=I[:64] or [a]
while len(I)%8:I.append(I[0]*0)
cv2.imwrite(tag+'.jpg',np.vstack([np.hstack(I[i:i+8]) for i in range(0,len(I),8)]))
