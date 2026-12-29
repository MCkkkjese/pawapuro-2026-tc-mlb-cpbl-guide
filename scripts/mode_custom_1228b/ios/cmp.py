import sys,struct
import numpy as np
E='/Applications/S2Arm.app/Contents/Resources/Engine'
sys.path.insert(0,E+'/graphics/nvn/tools')
from nso_image import load
M='/Volumes/威中Mac/本地switch/games/2026-2027/image/mac/'
img,h=load(M+'exefs/main'); print([tuple(map(hex,s)) for s in h.segs],hex(len(img)),h.build_id.hex(),h.flags)
import os
rd=lambda p:np.frombuffer(open(p,'rb').read(),'<u4')
base=rd(M+'main.patched.bin.stadium_names.bak'); cur=rd(M+'main.patched.bin'); new=rd('ios/mac0/main.patched.bin')
o=np.zeros(len(base),'<u4'); b=bytes(img)+b'\0'*(-len(img)%4); a=np.frombuffer(b,'<u4'); n=min(len(a),len(o)); 
print(len(base)*4,len(cur)*4,len(new)*4,len(a)*4)
o=a[:n]
print('原檔vs當初產物不同字數',(o!=base[:n]).sum(),'新跑vs當初', (new[:min(len(new),len(base))]!=base[:min(len(new),len(base))]).sum())
d=np.nonzero(cur!=base)[0]; print('我改的字',len(d),hex(d.min()*4),hex(d.max()*4), '超出原映像',(d>=n).sum())
rw=o!=base[:n]
ov=[i for i in d if i<n and rw[i]]; print('改到轉換器也動過的字',len(ov))
for i in ov[:60]: print(hex(i*4),'%08x %08x %08x'%(o[i],base[i],cur[i]))
for s in h.segs: print(hex(s[1]), ((d*4>=s[1])&(d*4<s[1]+s[2])).sum())
gap=[i for i in d if not any(s[1]<=i*4<s[1]+s[2] for s in h.segs)]; print('段外',len(gap),[hex(x*4) for x in gap[:20]])
np.save('ios/d.npy',d)
