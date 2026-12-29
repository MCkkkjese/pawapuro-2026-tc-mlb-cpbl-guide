import glob,cv2,numpy as np,sys
n,a,b,st=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]);I=[]
for i in range(a,b,st):
  x=cv2.imread(f'{n}_{i:03d}.jpg')
  if x is None:continue
  x=cv2.resize(x,(400,235));cv2.putText(x,str(i),(4,30),0,.6,(0,255,255),2);I.append(x)
while len(I)%6:I.append(I[0]*0)
cv2.imwrite('m.jpg',np.vstack([np.hstack(I[i:i+6]) for i in range(0,len(I),6)]))
