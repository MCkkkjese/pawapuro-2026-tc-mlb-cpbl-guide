"""本壘上空鏡頭：雙面畫 vs 只畫正面。正面＝三角形排列方向（並回報和頂點法線一致的比例）"""
import sys,re;sys.path[:0]=['.','../libs','../球場預覽','../球場工具v2'];import numpy as np,scene as SC,gds
from concurrent.futures import ProcessPoolExecutor
def f(a):
    lab,n,new=a;r=open(f'輸出/{n}.CHK','rb').read() if new==1 else gds.raw(n+'.CHK',new and 1);s=SC.Scene(r);V=s.V.reshape(-1,3,12);g=np.cross(V[:,1,:3]-V[:,0,:3],V[:,2,:3]-V[:,0,:3]);k=np.array(['_p02_' in x for x in s.names])[s.mt];ag=float(((g*V[...,3:6].mean(1)).sum(1)>0)[k].mean());V0,m0=s.V,s.mt;o=[]
    for mode in(0,1,-1):
        p=[]
        for y,z in((15.4,18.9),(22,28),(30,40),(35,47),(40,54)):
            c=np.array([0,y,z]);q=np.ones(len(V),bool) if not mode else mode*((c-V[:,0,:3])*g).sum(1)>0;s.V=V[q].reshape(V0[:len(q)].shape[:0]+V[q].shape) if V0.ndim==3 else V[q].reshape(-1,V0.shape[-1]);s.mt=m0[q]
            al,nm,idb,zb=s.render((0,y,z),(0,0,-3),40,240,135,ss=1,raw=True);p.append(round(float(((idb>=0)&(zb<np.hypot(y,z+3)*.6)).mean()),2))
        o.append(p)
    return lab,n,'排列與法線一致',round(ag,2),'雙面',o[0],'只畫正面',o[1],'只畫反面',o[2]
if __name__=='__main__':
    J=[('日職',n,0) for n in('DKOSHIEN','DNAGOYA','DOSAKA','DSEIBU','DAQUA','DCHIBA','DHIROSHIMA','DKOBE')]+[('我們',n,1) for n in('DKOBE','DIRIS','DSCHOOL','DBLUE','DKASENJIKI')]
    with ProcessPoolExecutor(4) as e:
        for r in e.map(f,J):print(*r,flush=True)
