import sys,struct,hashlib
import numpy as np
E='/Applications/S2Arm.app/Contents/Resources/Engine'
sys.path.insert(0,E+'/graphics/nvn/tools')
from nso_image import load
M='/Volumes/威中Mac/本地switch/games/2026-2027/image/mac/'
raw=open(M+'exefs/main','rb').read(); img,h=load(M+'exefs/main')
rd=lambda p:np.frombuffer(open(p,'rb').read(),'<u4')
base=rd(M+'main.patched.bin.stadium_names.bak'); cur=rd(sys.argv[1] if len(sys.argv)>1 else M+'main.patched.bin')
b=bytes(img)+b'\0'*(-len(img)%4); a=np.frombuffer(b,'<u4').copy(); n=len(a)
d=np.nonzero(cur[:n]!=base[:n])[0]; assert (cur[n:]!=base[n:]).sum()==0
a[d]=cur[d]; im=a.tobytes()[:len(img)]
hd=bytearray(raw[:0x100]); print(hd[0xc:0x10].hex(), raw[0x100:h.segs[0][0]])
T=0x2e84000; segs=[(0,T),(h.segs[1][1],h.segs[1][2]),(h.segs[2][1],h.segs[2][2])]
off=h.segs[0][0]; out=bytearray(raw[:off])
for i,(m,s) in enumerate(segs):
    struct.pack_into('<III',out,0x10+0x10*i,len(out),m,s); struct.pack_into('<I',out,0x60+4*i,s)
    out[0xa0+32*i:0xc0+32*i]=hashlib.sha256(im[m:m+s]).digest(); out+=im[m:m+s]
open('ios/main','wb').write(out); r,h2=load('ios/main'); assert bytes(r)==im and h2.build_id==h.build_id; print('ok',len(out))
