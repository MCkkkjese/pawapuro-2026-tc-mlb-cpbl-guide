import sys;a=sys.argv[1:];sys.argv=['x'];sys.path[:0]=['.','../球場工具v2','../libs','../球場預覽']
import numpy as np,cv2,struct,注入 as J
R=[]
for c in a:
  raw=open(f'輸出/{c}.CHK','rb').read();B=J.Body(raw);row=[]
  for m in B.mats('p01_ground'):
    n=m['mesh']['name'][20:]
    if not('turf1' in n or 'dirt' in n):continue
    ids=list(B.ids(m));print(c,n[-18:],ids)
    for i in ids:
      T=B.tdict(i);c0=T['chunk'];im=B.img(i);print('  ',i,T['name'][-38:],T['w'],T['h'],'blob',T['blob'],'slot',T['slot'],'hdr',B.hdr[c0+0x40:c0+0x60].hex(),im.reshape(-1,im.shape[2]).mean(0).round(1),__import__('zlib').crc32(B.gpu[T['slot']]))
      row.append(cv2.resize(im[...,:3][...,::-1],(200,200)))
  R.append(np.hstack(row))
w=max(r.shape[1] for r in R);cv2.imwrite('/Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b/m.jpg',np.vstack([np.pad(r,((0,0),(0,w-r.shape[1]),(0,0))) for r in R]))
