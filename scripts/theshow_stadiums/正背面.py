"""逐個零件列出：本壘上空鏡頭看到的是正面還是背面。python 正背面.py"""
import sys,re,collections;sys.path[:0]=['.','../libs','../球場預覽','../球場工具v2'];import numpy as np,scene as SC,gds
def cull(s,c):
    V=s.V.reshape(-1,3,12)[...,:3];return ((c-V[:,0])*np.cross(V[:,1]-V[:,0],V[:,2]-V[:,0])).sum(1)>0
def go(r,cams=((15.4,18.9),(22,28),(30,40),(35,47),(40,54)),xs=(0,)):
    s=SC.Scene(r);V0,m0=s.V,s.mt;out=[]
    for x in xs:
        for y,z in cams:
            k=cull(s,np.array([x,y,z]));T=V0.reshape(-1,3,12);s.V=T[k].reshape((-1,)+V0.shape[1:]);s.mt=m0[k];al,nm,idb,zb=s.render((x,y,z),(x*.4,0,-3),40,240,135,ss=1,raw=True);s.V,s.mt=V0,m0
            q=(idb>=0)&(zb<np.hypot(np.hypot(x*.6,y),z+3)*.6);C=collections.Counter({s.names[a].split('_',1)[1][-34:-4]:round(c/q.size,2) for a,c in zip(*np.unique(idb[q],return_counts=True))});out.append((x,y,round(float(q.mean()),2),C.most_common(2)))
    return out
if __name__=='__main__':
    from 舊版鏡頭 import read,D
    print('舊芬威 1223h 只畫正面',*go(read(D+'/RES00.RDI.bak_before_stamp_1798030821','DKOBE.CHK')),sep='\n ')
    for n in('DKASENJIKI','DOSAKA','DNAGOYA','DKOSHIEN'):print(n,*go(gds.raw(n+'.CHK',0) if n!='DKASENJIKI' else open(f'輸出/{n}.CHK','rb').read()),sep='\n ')
