import mem,json,struct,subprocess,cv2,numpy as np,time
R=json.load(open('cz/lprm.json'));O=[mem.rd(a,57*4) for a in R]
def shot(n):time.sleep(.5);subprocess.run(['./s.sh','w1','960'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);a=cv2.resize(cv2.imread('w1.jpg'),(480,270));cv2.putText(a,n,(4,16),0,.5,(0,255,255),1);return a
def st(k,v):
    for a in R:
        for i,x in zip(k,v):mem.wr(a+4*i,struct.pack('<f',x))
def rs():
    for a,o in zip(R,O):mem.wr(a,o)
I=[shot('orig')];base=np.frombuffer(O[0],'<f4')
for i in range(13,57):
    if i in(24,):pass
    v=base[i];n=v*3 if v>0 else (v+2 if v<0 else .5)
    if i in(20,31,42,53):n=v+2
    st([i],[n]);a=shot('%d: %.2f>%.2f'%(i,v,n));rs();d=np.abs(a[60:200].astype(int)-I[0][60:200]).mean()
    if d>1.5:I.append(a);print(i,round(float(v),3),round(float(n),3),'差',round(float(d),1))
while len(I)%4:I.append(I[0]*0)
cv2.imwrite('m.jpg',np.vstack([np.hstack(I[k:k+4]) for k in range(0,len(I),4)]))
