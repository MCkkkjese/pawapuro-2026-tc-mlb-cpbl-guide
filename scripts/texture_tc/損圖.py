"""把 dmg/*.jsonl 裡擦過頭的格子排成圖（上原下新），同樣外觀只列一次"""
import json,glob,os,numpy as np,hashlib;from live import Live;from dec import *;from work import V;from PIL import Image,ImageDraw
R=[json.loads(l) for p in glob.glob('dmg/*.jsonl') for l in open(p)];print(len(R),[sum(r[0]>t for r in R) for t in(.05,.1,.15,.2,.3,.5)])
D=sorted([r for r in R if r[0]>.15 and r[1]>60],key=lambda r:(r[2],r[3]));print(len(D));L=Live();S={};W=1600;H=2400;im=Image.new('RGB',(W,H),(70,0,70));d=ImageDraw.Draw(im);x=y=rh=pg=0;Z=os.environ['Z'];I=[]
for fr,ar,k,m,b,t in D:
    p=f'new/{m}.npy'
    if not os.path.exists(p):continue
    if m not in S:S={m:(decode(L.read(k),V[m]),np.load(p))}
    a,n=S[m];h=b[3]-b[1];g=int(max(8,h*.35));q=(slice(max(0,int(b[1])-g),int(b[3])+g),slice(max(0,int(b[0])-g),int(b[2])+g));A,N=a[q],n[q];s=hashlib.md5(A.tobytes()).hexdigest()
    if s in I:continue
    I.append(s);sc=min(1.3,56/A.shape[0],300/A.shape[1]);z=(max(1,int(A.shape[1]*sc)),max(1,int(A.shape[0]*sc)));cw=max(z[0],70)+4;ch=2*z[1]+15
    if x+cw>W:x=0;y+=rh+2;rh=0
    if y+ch>H:im.save(f'{Z}/dg_{pg}.png');pg+=1;im.paste((70,0,70),(0,0,W,H));x=y=rh=0
    im.paste(Image.fromarray(flat(A)).resize(z),(x,y+11));im.paste(Image.fromarray(flat(N)).resize(z),(x,y+13+z[1]));d.text((x,y-1),f'{m[:4]}@{int(b[0])},{int(b[1])}',fill=(0,255,120));x+=cw;rh=max(rh,ch)
im.crop((0,0,W,y+rh)).save(f'{Z}/dg_{pg}.png');print(len(I),'頁',pg+1)
