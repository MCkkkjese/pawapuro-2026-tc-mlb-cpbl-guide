"""python 看檔.py CHK 輸出.png [最多張]：該檔每張有改的貼圖，左原右新"""
import sys,os;from live import Live;from dec import *;from work import V;from PIL import Image,ImageDraw
k,out=sys.argv[1:3];L=Live();b=L.read(k);rs=[r for r in V.values() if r[0]==k and os.path.exists(f'new/{r[9]}.npy')];W=1600;x=y=rh=0;im=Image.new('RGB',(W,6000),(70,0,70));d=ImageDraw.Draw(im)
for r in sorted(rs,key=lambda r:r[2]*r[3])[:int(sys.argv[3]) if len(sys.argv)>3 else 400]:
    p=[decode(b,r),np.load(f'new/{r[9]}.npy')];h,w=p[0].shape[:2];s=min(1,390/w,400/h);sz=(int(w*s),int(h*s));cw=sz[0]*2+8
    if x+cw>W:x=0;y+=rh+14;rh=0
    if y+sz[1]>5900:break
    d.text((x,y),r[9][:6],fill=(0,255,120))
    bg=flat(p[0])
    for i,q in enumerate(p):im.paste(Image.fromarray(flat(q)).resize(sz),(x+i*(sz[0]+2),y+12))
    x+=cw;rh=max(rh,sz[1])
im.crop((0,0,W,y+rh+14)).save(out);print(len(rs))
