import json,sys,pickle,numpy as np
from live import Live;from dec import decode;from PIL import Image,ImageDraw
tx={}
for r in pickle.load(open('tex.pkl','rb')):
    if len(r)>9:tx.setdefault(r[9],r)
L=Live();a0,b0=int(sys.argv[1]),int(sys.argv[2]);R=json.load(open(sys.argv[4] if len(sys.argv)>4 else '糊.json'))[a0:b0];C=Image.new('RGB',(1560,2300));x=y=h=0
for m,*_ in R:
    a=decode(L.read(tx[m][0]),tx[m]);b=np.load(f'new/{m}.npy');half=lambda z:(z[...,3]>25)&(z[...,3]<225);d=half(b)&~half(a);d=d if d.sum()>150 else (a!=b).any(2);ys,xs=np.where(d if d.any() else a[...,3]>0);cx,cy=int(np.median(xs)),int(np.median(ys))
    W,H=380,130;x0=max(0,min(cx-W//2,a.shape[1]-W));y0=max(0,min(cy-H//2,a.shape[0]-H));t=[]
    for z in(a,b):
        z=z[y0:y0+H,x0:x0+W].copy();i=Image.new('RGBA',(z.shape[1],z.shape[0]),(70,60,110,255));i.alpha_composite(Image.fromarray(z));t.append(i.convert('RGB'))
    c=Image.new('RGB',(W,H*2+16));c.paste(t[0],(0,12));c.paste(t[1],(0,H+15));ImageDraw.Draw(c).text((0,0),f'{m[:8]} {tx[m][0]} {x0},{y0}',fill=(0,255,120))
    if x+W>1560:x=0;y+=H*2+24
    C.paste(c,(x,y));x+=W+8
C.crop((0,0,1560,min(2300,y+400))).save(sys.argv[3])
