"""python 三看.py 輸出.png md5前綴…：每張 原圖｜舊版(new_1223f)｜新版，裁到有改的範圍"""
import sys,os,numpy as np;from live import Live;from dec import *;from work import V;from PIL import Image,ImageDraw
import pickle
O=pickle.load(open('seg.pkl','rb'));HM={g[4][:6]:m for m,gs in O.items() for g in gs if m in V}
L=Live();im=Image.new('RGB',(1600,5000),(70,0,70));d=ImageDraw.Draw(im);x=y=rh=0
for p in sys.argv[2:]:
    m=HM.get(p) or next(k for k in V if k.startswith(p));r=V[m];a=decode(L.read(r[0]),r);bs=[np.load(f'{k}/{m}.npy') if os.path.exists(f'{k}/{m}.npy') else a for k in('new_1223f','new')];c=(a!=bs[0]).any(2)|(a!=bs[1]).any(2)
    if not c.any():continue
    ys,xs=np.where(c);s_=(slice(max(0,ys.min()-6),ys.max()+7),slice(max(0,xs.min()-6),xs.max()+7));q=[z[s_] for z in(a,*bs)];h,w=q[0].shape[:2];s=min(1,520/w,420/h);sz=(max(1,int(w*s)),max(1,int(h*s)));cw=max(sz[0]*3+10,80)
    if x+cw>1600:x=0;y+=rh+14;rh=0
    if y+sz[1]>4950:break
    d.text((x,y),p[:6]+' '+r[0],fill=(0,255,120))
    for i,z in enumerate(q):im.paste(Image.fromarray(flat(z)).resize(sz),(x+i*(sz[0]+3),y+12))
    x+=cw;rh=max(rh,sz[1])
im.crop((0,0,1600,y+rh+14)).save(sys.argv[1])
