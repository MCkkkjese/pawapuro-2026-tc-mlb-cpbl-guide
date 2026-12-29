"""看圖.py md5前綴[@x0,y0,x1,y1] ... → cmp/w.png（上原下新）"""
import sys,os,pickle,numpy as np
from live import Live;from dec import decode;from PIL import Image
tx={}
for r in pickle.load(open('tex.pkl','rb')):
    if len(r)>9:tx.setdefault(r[9],r)
L=Live();T=[]
for q in sys.argv[1:]:
    p,_,b=q.partition('@');m=next(k for k in tx if k.startswith(p));a=decode(L.read(tx[m][0]),tx[m]);n=np.load(f'new/{m}.npy') if os.path.exists(f'new/{m}.npy') else a
    b=list(map(int,b.split(','))) if b else [0,0,a.shape[1],a.shape[0]]
    im=[Image.new('RGBA',(b[2]-b[0],b[3]-b[1]),(70,60,110,255)) for _ in 'ab']
    for i,z in zip(im,(a,n)):i.alpha_composite(Image.fromarray(z[b[1]:b[3],b[0]:b[2]].copy()))
    c=Image.new('RGB',(im[0].width,im[0].height*2+4));c.paste(im[0].convert('RGB'),(0,0));c.paste(im[1].convert('RGB'),(0,im[0].height+4));s=min(2,640/c.width);T.append(c.resize((int(c.width*s),int(c.height*s))))
x=y=h=0;C=Image.new('RGB',(1500,2400))
for t in T:
    if x+t.width>1500:x=0;y+=h+8;h=0
    C.paste(t,(x,y));x+=t.width+8;h=max(h,t.height)
C.crop((0,0,1500,min(2400,y+h))).save('cmp/w.png')
