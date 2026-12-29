"""不重建，先試：換成原廠分界後，跟球／側邊／打擊鏡頭還會不會被擋。python 試分界.py 角度 CHK…"""
import sys;from 守備鏡頭 import *
def ang(c,z0=-25):return np.abs(np.degrees(np.arctan2(c[...,0],-(c[...,2]-z0))))
def go(n,L_=58.):
    q=f'{H}/輸出/SPECT_{n[1:]}.CHK';g=G(open(f'{H}/輸出/{n}.CHK','rb').read(),open(q,'rb').read());c=g.V.mean(1);a=ang(c);r=np.hypot(c[:,0],c[:,2]);pt=np.array(['觀' if k else re.search(r'_(p\d\d)_',x)[1] for x,k in zip(g.names,g.cr)])[g.m]
    old=~np.isin(pt,['p02','p06'])&((pt!='觀')|(a<=L_));new=(a<=L_)&((r>25)|(pt=='觀'));o=[]
    for lab,k in(('舊',old),('新',new)):
        V,m,cu,nn=np.ascontiguousarray(g.V[k]),g.m[k],g.cu[k],g.n[k];R=[];B=[]
        for nm,b in cams():
            for kind,cc,t,fov in(('跟球',(b[0],35,b[2]+53),(b[0],1,b[2]),23.),('側邊',(24.46,13.05,19.98),b,None)):
                fov=fov or float(np.clip(500/max(np.linalg.norm(np.subtract(b,cc)),1),4,60));w=~cu|(((np.asarray(cc,'f4')-V[:,0])*nn).sum(1)>0);T=np.ascontiguousarray(V[w]);i,z=ras(T,cc,t,fov);_,zf=ras(g.F,cc,t,fov);f=zf<1e8;h=f&(z<zf*.985);R.append((round(float(h.sum()/max(f.sum(),1)),2),kind+nm));B.append(h[41:50,76:85].mean()>.5)
        R.sort(reverse=True);o.append(f'{lab}：平均蓋 {np.mean([x[0] for x in R]):.3f} 球被蓋 {sum(B)}/{len(B)} 最糟 {R[:4]}')
    print(n,'\n  '+'\n  '.join(o),flush=True)
if __name__=='__main__':
    for n in sys.argv[2:]:go(n,float(sys.argv[1]))
