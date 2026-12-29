import cv2,numpy as np,sys
W=int(sys.argv[1]);R=[]
for r in sys.argv[2:]:
    c=[]
    for f in r.split(','):
        a=cv2.imread(f+'.jpg');h=int(W*.5625);a=np.zeros((h,W,3),'u1') if a is None else cv2.resize(a,(W,h));cv2.putText(a,f,(4,16),0,.5,(0,255,255),1);c.append(a)
    R.append(np.hstack(c))
cv2.imwrite('m.jpg',np.vstack(R))
