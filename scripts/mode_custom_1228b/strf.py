import sys,numpy as np,struct,re
b=open('/Volumes/威中Mac/實況野球2026/模式測試/mac/main.patched.bin','rb').read();w=np.frombuffer(b,'<u4',0x2ed0000//4)
I=np.flatnonzero((w&0x9f000000)==0x90000000);x=w[I].astype(np.int64);im=((x>>5&0x7ffff)<<2|x>>29&3);im=np.where(im>>20,im-(1<<21),im);PG=((I*4)&~0xfff)+im*4096
def refs(t):
  r=[]
  for i,q in zip(I[PG==t&~0xfff],x[PG==t&~0xfff]):
    for j in range(1,8):
      y=int(w[i+j])
      if y&0xffc00000==0x91000000 and y>>10&0xfff==t&0xfff and y>>5&31==q&31:r.append(hex(int(i)*4));break
  k=-1;Q=struct.pack('<Q',t)
  while (k:=b.find(Q,k+1,0x6000000))>=0:r.append('p'+hex(k))
  return r
if __name__=='__main__':
  for s in sys.argv[1:]:
    k=0x2ed0000
    while (k:=b.find(s.encode(),k+1,0x5400000))>0:
      a=b.rfind(b'\0',0,k)+1;print(hex(a),b[a:a+160].split(b'\0')[0].decode('utf8','replace')[:70],refs(a)[:5])
