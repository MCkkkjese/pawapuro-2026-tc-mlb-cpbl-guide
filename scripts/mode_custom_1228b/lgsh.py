import pickle,cv2,numpy as np
S=pickle.load(open('lgout/sh.pkl','rb'));W=2060;x=y=rh=0;C=np.zeros((6000,W,3),np.uint8)
for n,i in sorted(S,key=lambda t:-t[1].shape[0]):
  if 'PEN_AL' in n:i=cv2.resize(i[:700],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)
  if 'RANK' in n or n.endswith('_162'):i=i[:260]
  if 'EV_TTL' in n:i=i[:520]
  if 'BEST9' in n or 'REC_CS' in n:i=i[:760,:700]
  h,w=i.shape[:2]
  if x+w>W:x=0;y+=rh+16;rh=0
  C[y+14:y+14+h,x:x+w]=i;cv2.putText(C,n,(x,y+11),0,.45,(0,255,0),1);x+=w+4;rh=max(rh,h)
C=C[:y+rh+16];print(C.shape);k=C.shape[0]//2;cv2.imwrite('m.jpg',C[:k]);cv2.imwrite('m1.jpg',C[k:])
