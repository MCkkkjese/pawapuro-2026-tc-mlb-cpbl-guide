"""python 坑蓋檢查.py 球場…  休息室坑內取樣點上方有沒有被補土邊（y=-0.055 的平面，環境.apron）蓋住（德州球場曾被補土邊蓋掉）"""
import sys;from 休息室鏡頭 import *;import 環境 as E
def go(n,k='D'):
    g=G(open(f'{H}/輸出/{k}{n}.CHK','rb').read(),open(f'{H}/輸出/SPECT_{n}.CHK','rb').read());V=np.concatenate([g.V[~g.cr[g.m]],g.F]).astype(float);D_=E.pits(V);nn=np.cross(V[:,1]-V[:,0],V[:,2]-V[:,0]);L=np.linalg.norm(nn,axis=1)+1e-12;o=[]
    for sg in D_:
        d=D_[sg];A,B=np.meshgrid(np.linspace(-.85,.85,30)*d['half'],np.linspace(d['back']+.5,d['front']-.5,6));p=d['c']+A.ravel()[:,None]*d['u']+B.ravel()[:,None]*d['f'];t=V[(np.abs(nn[:,1])>.95*L)&(np.abs(V[...,1]+.055).max(1)<.012)][...,[0,2]];hit=np.zeros(len(p),bool)
        for q in t[(t.min(1)<p.max(0)).all(1)&(t.max(1)>p.min(0)).all(1)]:
            s=[(q[(i+1)%3,0]-q[i,0])*(p[:,1]-q[i,1])-(q[(i+1)%3,1]-q[i,1])*(p[:,0]-q[i,0]) for i in range(3)];s=np.array(s);hit|=(s>=0).all(0)|(s<=0).all(0)
        o.append((sg,round(float(hit.mean()),2),'地板高',round(float(d['y']),2)))
    print('不通過' if max(x[1] for x in o)>.12 else '通過',n,o,flush=True)
for n in sys.argv[1:]:go(n)
