import cv2,sys,numpy as np
o,c,*f=sys.argv[1:];c=int(c);I=[cv2.imread(x+'.jpg') for x in f];h=min(i.shape[0] for i in I);w=min(i.shape[1] for i in I)
I=[i[:h,:w] for i in I]
while len(I)%c:I.append(np.zeros_like(I[0]))
cv2.imwrite(o+'.jpg',np.vstack([np.hstack(I[k:k+c]) for k in range(0,len(I),c)]),[1,88])
