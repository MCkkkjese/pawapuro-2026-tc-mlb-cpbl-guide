"""由 stage/TOP_TITLE 做出 libs/TOP_TITLE_繁中底.chk（第 2 張貼圖從原版重畫「開始遊戲」）"""
import sys,zlib,cv2,numpy as np;sys.path[:0]=['../libs']
import rdblib,txlib
from eng import mk,stamp
from PIL import Image
K='TOP_TITLE.CHK';z=zlib.decompress(open(f'stage/{K}.z','rb').read());o=rdblib.RdiIndex().read_chk(K)[1];assert len(z)==len(o)
t,p=txlib.locate(o)[1];assert txlib.locate(z)[1][1]==p;N=t['blob'];a=txlib.unswizzle(o[p:p+N],8192,1024,1<<t['bh']).reshape(1024,2048,4).copy();q=a.copy()
Y0,Y1,X0,X1=160,258,1320,1745;c=a[Y0:Y1,X0:X1];y=(c[...,1]>40)&(c[...,0]>200)&(c[...,2]<170);y[:14]=0;y[-12:]=0
m=cv2.dilate(y.astype(np.uint8),np.ones((5,5),np.uint8));m[:13]=0;m[-10:]=0;c[...,:3]=cv2.inpaint(c[...,:3].copy(),m,4,cv2.INPAINT_NS)
stamp(a,((1325+1737)/2,208),'開始遊戲',mk([255,243,130],[]),56,400,'黑',shear=.15)
d=(a!=q).any(2);ys,xs=np.where(d);print('變動範圍',xs.min(),ys.min(),xs.max(),ys.max())
s=bytes(txlib.swizzle(a.reshape(1024,8192),8192,1024,1<<t['bh'],N));assert len(s)==N
open('../libs/TOP_TITLE_繁中底.chk','wb').write(z[:p]+s+z[p+N:]);Image.fromarray(a[140:280,1290:1780]).convert('RGB').save('cmp/w.png')
