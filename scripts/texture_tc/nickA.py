import sys;from eng import *;import live;from dec import *;import pickle;from obox import B as OB;from nickfix import A
from multiprocessing import Pool
V={r[0]:r for r in pickle.load(open('uni.pkl','rb')) if r[0].startswith('CSNA')}
os=__import__('os');os.makedirs('out',exist_ok=True)
BX={106:(156,352),170:(188,318),190:(124,382),174:(82,428),216:(126,382),217:(146,350)}
LG={375:(104,408),376:(128,496),377:(128,496)}
def one(n):
    L=live.Live();r=V[f'CSNA{n:03}.CHK'];a=decode(L.read(r[0]),r);b=a.copy();x=[t for t in OB[r[9]]];op=(a[26:38,50:80,3]>120).mean()>.5 or ((a[4:60,40:470,3]>200).mean()>.45 and n not in (129,381)) or n in(100+6,170,174,190,216,217)
    x=[min(t[2] for t in x),6,max(t[4] for t in x),56] if x else [60,8,450,54]
    k=dict(pad=6,font_='黑',pol='亮',h=36,center=(256,32),maxw=440)
    if not op:x=[20,6,492,56]
    if n in BX:x=[BX[n][0],6,BX[n][1],56]
    if op:
        d=max(8,min(20,int((512-(x[2]-x[0]))/2)));k.update(w=5,trans=False)
    if n in BX:
        q=V['CSNA101.CHK'];z=decode(L.read(q[0]),q);y=OB[q[9]];replace(z,[min(t[2] for t in y),6,max(t[4] for t in y),56],'歸',pad=6,font_='黑',pol='亮',h=36,w=5,trans=False,center=(256,32));k.update(style=replace.last,erasebox=(BX[n][0]-3,2,BX[n][1]+3,62),comp=False,erase=8,pad=2)
    if n in(391,392):return n,True,np.hstack([flat(a),flat(b)])
    if n in LG:k.update(center=((LG[n][0]+LG[n][1])/2,32),maxw=LG[n][1]-LG[n][0],h=30);x=[LG[n][0],8,LG[n][1],54]
    T={161:'堅實的'}.get(n) or (A[n][:-1]+'的' if A[n].endswith('の') else A[n])
    ok=replace(b,x,T,**k)
    np.save(f'out/CSNA{n:03}.npy',b);return n,ok is not None,np.hstack([flat(a),flat(b)])
if __name__=='__main__':
    with Pool(8) as p:R=p.map(one,[int(x) for x in sys.argv[1:]] or range(1,393),chunksize=10)
    print('失敗',[n for n,o,_ in R if not o]);Z='/Volumes/威中Mac/實況野球2026/工作區/'
    op=[r for r in R if (r[2][4:60,40:100].std()>12)];pl=[r for r in R if r not in op] if False else None
    for k in range(0,len(R),132):
        im=[r[2] for r in R[k:k+132]];im+= [np.zeros_like(im[0])]*(-len(im)%3);Image.fromarray(np.vstack([np.hstack(im[i:i+3]) for i in range(0,len(im),3)])).resize((1536,-(-len(im)//3)*32*1),1).save(f'{Z}na{k//132}.png')
