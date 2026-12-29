"""找出擦字擦糊的圖：改過的區域裡半透明像素比原圖多很多，或大片平滑拖影 → 糊.json"""
import glob,json,pickle,numpy as np
from live import Live;from dec import decode;from multiprocessing import Pool
tx={}
for r in pickle.load(open('tex.pkl','rb')):
    if len(r)>9:tx.setdefault(r[9],r)
def f(p):
    m=p[4:-4];r=tx[m];a=decode(Live().read(r[0]),r);b=np.load(p);ch=(a!=b).any(2);n=int(ch.sum())
    if n<50:return m,r[0],0,0,n
    half=lambda z:(z[...,3]>25)&(z[...,3]<225)
    ex=int((half(b)&ch).sum())-int((half(a)&ch).sum())
    s1=(a[...,3]<8).mean()>.15
    return m,r[0],round(ex/n,3) if s1 else 0,ex,n
if __name__=='__main__':
    with Pool(8) as q:R=q.map(f,sorted(glob.glob('new/*.npy')),chunksize=16)
    R=sorted([x for x in R if x[2]>.08 and x[3]>250],key=lambda x:-x[2]);json.dump(R,open('糊.json','w'));print(len(R));[print(x[0][:8],*x[1:]) for x in R[:70]]
