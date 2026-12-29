import sys;sys.path.insert(0,'/Volumes/威中Mac/實況野球2026/libs')
import rdblib as R,struct,zlib,txlib,numpy as np,cv2,glob
M='/Volumes/威中Mac/實況野球2026/模式測試/mods/S2Arm_Stadium_Mod/romfs/cdvdroot'
d=R.crypt_bytes(open(M+'/RES00.RDI','rb').read(),R.RDI_KEY)
f3=struct.unpack_from('<I',d,12)[0];n=struct.unpack_from('<I',d,16)[0];t2=struct.unpack_from('<I',d,36)[0];off=48+(16 if f3==2 else 8)
no=struct.unpack_from('<%dI'%n,d,off);eo=off+n*4;nb=eo+n*9+t2*8
N={}
for i,o in enumerate(no):N[d[nb+o:d.index(b'\0',nb+o)].decode()]=i
def info(nm):return struct.unpack_from('<IIB',d,eo+N[nm]*9)
RS=None
def body(nm):
  global RS
  v,s,f=info(nm)
  if v<R.RES10_SECTOR_BASE:
    if RS is None:RS=R.RdiIndex()
    return RS.read_chk(nm)[1]
  with open(M+'/RES10.RDB','rb') as h:h.seek((v-R.RES10_SECTOR_BASE)*512);raw=h.read((s+0x1000)//4*4)
  x=R.crypt_bytes(raw,R.RDI_KEY^R.generate_key(nm))
  return zlib.decompressobj().decompress(x[32:]) if f&0x20 else x[32:s]
def sheet(nm,out,W=1280):
  b=body(nm);C=[]
  for t,o in txlib.locate(b):
    if t['fmt']!=75:print('略',t['name'],t['fmt'],t['w'],t['h']);continue
    a=np.asarray(txlib.decode_bc7(b,t,o))[:,:,:4];bg=np.full(a.shape[:2]+(3,),110,np.uint8);al=a[:,:,3:]/255.;im=(a[:,:,2::-1]*al+bg*(1-al)).astype(np.uint8)
    s=200/max(im.shape[:2]);im=cv2.resize(im,None,fx=s,fy=s);c=np.zeros((225,205,3),np.uint8);c[:im.shape[0],:im.shape[1]]=im;cv2.putText(c,t['name'][:26],(0,218),0,.42,(255,255,255),1);C.append(c)
  while len(C)%6:C.append(np.zeros_like(C[0]))
  g=np.vstack([np.hstack(C[i:i+6]) for i in range(0,len(C),6)]);cv2.imwrite(out,g);return b
if __name__=='__main__':sheet(sys.argv[1],sys.argv[2])
