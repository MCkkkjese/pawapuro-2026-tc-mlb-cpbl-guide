import sys,numpy as np,cv2,struct
b=open('shot.raw','rb').read();w,h,f,_=struct.unpack_from('<4I',b);d=np.frombuffer(b,np.uint8,offset=16).reshape(h,w*8)
if f in(80,81):i=d[:,:w*4].reshape(h,w,4)[:,:,:3]
elif f in(70,71):i=d[:,:w*4].reshape(h,w,4)[:,:,2::-1]
elif f==115:
  x=np.frombuffer(d.tobytes(),'<f2').reshape(h,w,4)[:,:,2::-1].astype('f4');i=(np.clip(np.where(x<=.0031308,x*12.92,1.055*np.maximum(x,1e-6)**(1/2.4)-.055),0,1)*255).astype('u1')
else:
  v=np.frombuffer(d[:,:w*4].tobytes(),'<u4').reshape(h,w);a,g,c=(v&1023)>>2,(v>>10&1023)>>2,(v>>20&1023)>>2;i=np.dstack([a,g,c] if f==94 else [c,g,a]).astype('u1')
W=int(sys.argv[2]) if len(sys.argv)>2 else 640
i=cv2.resize(i,(W,h*W//w),interpolation=cv2.INTER_AREA);cv2.imwrite(sys.argv[1]+'.jpg',cv2.copyMakeBorder(i,W//40,0,0,0,cv2.BORDER_CONSTANT));print(w,h,f) if len(sys.argv)>3 else 0
