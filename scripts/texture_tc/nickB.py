import sys,os;from eng import *;from dec import flat;from obox import B as OB;from nickfix import B as T;import pickle
from multiprocessing import Pool
V={r[0]:r for r in pickle.load(open('uni.pkl','rb')) if r[0].startswith('CSNB')}
S=np.load('csnb.npy',mmap_mode='r')
def join(a):
    f=np.zeros((92,662,4),np.uint8);f[:,:508]=a[:92,:508];f[0:32,508:]=a[94:126,4:158];f[32:62,508:]=a[96:126,164:318];f[62:92,508:]=a[96:126,324:478];return f
def split(f,a):
    o=a.copy();o[:92,:512]=f[:,:512];g=np.pad(f,((0,8),(0,0),(0,0)))
    o[94:128,0:158]=g[0:34,504:662];o[94:128,160:318]=g[30:64,504:662];o[94:128,320:478]=g[60:94,504:662];return o
blue=join(np.array(S[1]));plate=blue.copy();plate[:,60:600]=blue[:,56:57]
def one(n):
    a=np.array(S[n-1]);f=join(a);g=f.copy();x=[t for t in OB[V[f'CSNB{n:03}.CHK'][9]] if t[3]<60];x0=max(14,min([t[2] for t in x] or [180]));x0=min(x0,268)
    isb=np.abs(f[40:60,20:44].astype(int)-blue[40:60,20:44]).mean()<4
    k=dict(font_='黑',pol='亮',h=58,center=(331,46),maxw=590,trans=False,pad=8)
    if isb:k.update(bgimg=plate,w=9);bx=[30,8,632,84]
    else:k.update(w=8);bx=[x0-4,8,662-x0+4,84]
    ok=replace(g,bx,T[n],**k);np.save(f'out/CSNB{n:03}.npy',split(g,a));return n,ok is not None,np.hstack([flat(f),flat(g)]),isb
if __name__=='__main__':
    with Pool(8) as p:R=p.map(one,[int(x) for x in sys.argv[1:]] or range(1,419),chunksize=8)
    print('失敗',[n for n,o,*_ in R if not o],'藍',sum(r[3] for r in R));Z='/Volumes/威中Mac/實況野球2026/工作區/'
    R=[r for r in R if not r[3]]+[r for r in R if r[3]]
    for k in range(0,len(R),144):
        im=[r[2] for r in R[k:k+144]];im+= [np.zeros_like(im[0])]*(-len(im)%4);q=np.vstack([np.hstack(im[i:i+4]) for i in range(0,len(im),4)]);Image.fromarray(q).resize((1560,q.shape[0]*1560//q.shape[1]),1).save(f'{Z}nb{k//144}.png')
