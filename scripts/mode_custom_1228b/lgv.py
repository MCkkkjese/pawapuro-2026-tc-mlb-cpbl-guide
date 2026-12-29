import sys,glob,numpy as np,cv2;R='/Volumes/威中Mac/實況野球2026'
for p in glob.glob(R+'/*/')+[R]:sys.path.append(p)
import txlib,texture2ddecoder as td
o=[]
for n in sys.argv[1:]:
  b=open('logo/'+n+'.CHK','rb').read()[-131072:]
  a=np.frombuffer(td.decode_bc7(txlib.unswizzle(b,512*4,64,int(8)).tobytes(),512,256),np.uint8).reshape(256,512,4)
  al=a[...,3:]/255.;o.append((a[...,:3]*al+120*(1-al)).astype(np.uint8))
cv2.imwrite('m.jpg',np.vstack(o))
