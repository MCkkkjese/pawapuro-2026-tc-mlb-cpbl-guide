"""材質 +0x0 的 0x200：有＝背面不畫？用原廠模型驗證：有這個位元的網格若要兩面可見，就得自己多做一份反面三角形；沒有的則不必"""
import sys,re,collections;sys.path[:0]=['.','../libs','../球場預覽','../球場工具v2'];import numpy as np,scene as SC,gds,chkmodel
from concurrent.futures import ProcessPoolExecutor
def f(n):
    r=gds.raw(n+'.CHK',0);M=chkmodel.parse(r);s=SC.Scene(r);F={m['mesh']['name']:int.from_bytes(r[m['off']:m['off']+4],'little') for m in M['mats'] if m['mesh']};T=s.V.reshape(-1,3,12)[...,:3];o={}
    for i,nm in enumerate(s.names):
        t=T[s.mt==i]
        if len(t)<4:continue
        q=np.round(t,3);key=lambda a:[tuple(map(tuple,x[np.lexsort(x.T)])) for x in a];g=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);k=key(q);D={}
        for a,b in zip(k,g):D.setdefault(a,[]).append(b)
        tw=sum(len(v) for v in D.values() if len(v)>1 and min(float(v[0]@w) for w in v[1:])<0);c=bool(F[nm]&0x200);w=re.search(r'net|kanaami|ami|fence|tesuri|rail|leaf|tree|ki_|wire|beam|pillar|frame|flag',nm.lower());o.setdefault((c,bool(w)),[]).append((nm.split('_',1)[1][-34:-4],round(tw/len(t),2)))
    return n,o
if __name__=='__main__':
    A={}
    with ProcessPoolExecutor(4) as e:
        for n,o in e.map(f,['DKOSHIEN','DNAGOYA','DOSAKA','DSEIBU','DAQUA','DCHIBA','DKOBE','DTOKYO','DJINGU','DHIROSHIMA','DYOKOHAMA','DMIYAGI']):
            for k,v in o.items():A.setdefault(k,[]).extend(v)
    for k,v in sorted(A.items()):
        t=np.array([x[1] for x in v]);print('有0x200' if k[0] else '無0x200','名稱像護網/欄杆/樹' if k[1] else '其他','網格',len(v),'自帶反面(>20%三角)的網格比例',round(float((t>.2).mean()),3),[x[0] for x in v if x[1]>.2][:4],'例',[x[0] for x in v][:6])
