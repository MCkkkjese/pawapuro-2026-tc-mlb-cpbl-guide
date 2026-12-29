"""透明底貼圖：把字切成一個個詞塊，去重後另存小圖給 OCR。輸出 seg.pkl {md5:[(x0,y0,x1,y1,hash)]}"""
import live,hashlib,pickle,re,sys,cv2,time;from dec import *;from work import items,V;from PIL import Image;from multiprocessing import Pool
def groups(a):
    S=(a[...,3]>90).astype(np.uint8);H,W=S.shape
    if S.mean()>.93:return []
    n,L,st,_=cv2.connectedComponentsWithStats(S);b=[[x,y,x+w,y+h] for x,y,w,h,ar in st[1:] if ar>=6 and h>=3]
    if len(b)>1500:return []
    ch=True
    while ch:
        ch=False;b.sort();i=0
        while i<len(b):
            j=i+1
            while j<len(b):
                p,q=b[i],b[j];hp,hq=p[3]-p[1],q[3]-q[1];ov=min(p[3],q[3])-max(p[1],q[1]);gap=max(q[0]-p[2],p[0]-q[2]);h=max(hp,hq)
                if gap>.6*h and q[0]>p[2]+.6*300:break
                if ov>.45*min(hp,hq) and gap<=max(2,.28*h) and h<4.5*max(8,min(hp,hq)) and h<200:
                    b[i]=[min(p[0],q[0]),min(p[1],q[1]),max(p[2],q[2]),max(p[3],q[3])];del b[j];ch=True
                else:j+=1
            i+=1
    return b
def work(rs):
    L=live.Live();o={}
    for r in rs:
        a=decode(L.read(r[0]),r);g=[]
        for x0,y0,x1,y1 in groups(a):
            h,w=y1-y0,x1-x0
            if h<11 or w<11 or h>260:continue
            c=a[max(0,y0-1):y1+1,max(0,x0-1):x1+1];k=hashlib.md5(c.tobytes()).hexdigest()[:16];p=f'seg/{k}.png'
            if not os.path.exists(p):
                q=np.pad(c,((12,12),(18,18),(0,0)));im=Image.fromarray(flat(q));s=min(4,max(1,72/h)) if h<72 else max(.4,min(1,96/h))
                im.resize((max(8,int(im.width*s)),max(8,int(im.height*s))),3).save(p)
            g.append((x0,y0,x1,y1,k))
        o[r[9]]=g
    return o
import os
if __name__=='__main__':
    t=time.time();R=sorted(r for r,_ in items() if not r[0].startswith('FES_BOOK_NAME'));O={}
    with Pool(8) as p:
        for o in p.imap_unordered(work,[R[i:i+12] for i in range(0,len(R),12)]):O.update(o)
    pickle.dump(O,open('seg.pkl','wb'));K={g[4] for v in O.values() for g in v};print(len(R),sum(map(len,O.values())),len(K),time.time()-t)
    K=sorted(K)
    for i in range(6):open(f'slist{i}.txt','w').write('\n'.join(f'seg/{k}.png' for k in K[i::6]))
