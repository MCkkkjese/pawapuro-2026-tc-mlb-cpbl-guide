"""漏翻的碎塊併回整詞 → $Z/mg/*.png 重新辨識。輸出 併塊.pkl {鍵:(md5,x0,y0,x1,y1)}"""
import live,os,re,pickle,numpy as np;from live import Live;from dec import *;from cells import C;from tr import tr;from work import V,J,K;from obox import B;from PIL import Image
from multiprocessing import Pool
Z=os.environ['Z'];SK=re.compile('^(SSC_|FES_BOOK|COL_IMG|TEAM|CESA|THX)')
def grp(m):
    O=pickle.load
    qs=[q for q in C[m] if not tr(q[4])];
    if not qs:return []
    b=[[int(v) for v in q[:4]]+[q[4],1] for q in qs]
    ch=True
    while ch:
        ch=False
        for i in range(len(b)):
            for j in range(i+1,len(b)):
                p,q=b[i],b[j];h=max(p[3]-p[1],q[3]-q[1]);ov=min(p[3],q[3])-max(p[1],q[1]);gap=max(p[0],q[0])-min(p[2],q[2])
                if ov>.5*min(p[3]-p[1],q[3]-q[1]) and gap<.45*h:
                    p,q=(p,q) if p[0]<=q[0] else (q,p);b[i]=[min(p[0],q[0]),min(p[1],q[1]),max(p[2],q[2]),max(p[3],q[3]),p[4]+q[4],p[5]+q[5]];del b[j];ch=True;break
            if ch:break
    return b
def job(ms):
    L=Live(orig=True);o=[]
    for m in ms:
        g=grp(m)
        if not g:continue
        r=V[m]
        try:a=decode(L.read(r[0]),r)
        except Exception:
            continue
        for x0,y0,x1,y1,t,n in g:
            whole=[x[0] for x in B.get(m,[]) if x[2]<(x0+x1)/2<x[4] and x[3]<(y0+y1)/2<x[5]];
            if not(K.search(t) or any(K.search(w) for w in whole)):continue
            p=max(3,(y1-y0)//8);X0,Y0,X1,Y1=max(0,x0-p),max(0,y0-p),min(a.shape[1],x1+p),min(a.shape[0],y1+p);c=flat(a[Y0:Y1,X0:X1]);s=max(1,min(4,80/max(1,y1-y0)));im=Image.fromarray(c).resize((int(c.shape[1]*s),int(c.shape[0]*s)),3);bg=Image.new('RGB',(im.width+60,im.height+40),tuple(int(v) for v in np.median(np.concatenate([c[0],c[-1]]),0)));bg.paste(im,(30,20));k=f'{m[:10]}_{x0}_{y0}';bg.save(f'{Z}/mg/{k}.png');o.append((k,(m,x0,y0,x1,y1,t,n,whole)))
    return o
if __name__=='__main__':
    os.makedirs(Z+'/mg',exist_ok=True);ms=sorted((m for m in C if not SK.match(V[m][0])),key=lambda m:V[m][0])
    with Pool(8) as p:R=dict(x for o in p.imap(job,[ms[i:i+12] for i in range(0,len(ms),12)]) for x in o)
    pickle.dump(R,open('併塊.pkl','wb'));print(len(R))
