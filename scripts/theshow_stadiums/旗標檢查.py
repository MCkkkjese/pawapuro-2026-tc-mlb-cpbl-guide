"""日職 12 座：拿掉「沒有主要旗標位元」的零件後，本壘上空鏡頭（雙面）還剩多少遮擋"""
import sys,re,collections;sys.path[:0]=['.','../libs','../球場預覽','../球場工具v2'];import numpy as np,scene as SC,gds,chkmodel
from concurrent.futures import ProcessPoolExecutor
def f(n):
    r=gds.raw(n+'.CHK',0);M=chkmodel.parse(r);ms=[m for m in M['mats'] if m['mesh']];pt=lambda m:(re.search('_(p[0-9][0-9])_',m['mesh']['name']) or [0,'-'])[1]
    op=collections.Counter(m['flags'] for m in ms if pt(m)=='p03').most_common(1)[0][0];bit=op&-op;no=[m for m in ms if not m['flags']&bit];cnt=collections.Counter(pt(m) for m in no);al=collections.Counter(pt(m) for m in ms)
    s=SC.Scene(r);hid=set(m['mesh']['name'] for m in no);k=np.array([x in hid for x in s.names]);o=[]
    for h in(0,1):
        p=[];C=collections.Counter();V0,m0=s.V,s.mt
        if h:q=~k[m0];s.V=V0.reshape(-1,3,12)[q].reshape((-1,)+V0.shape[1:]);s.mt=m0[q]
        for y,z in((15.4,18.9),(22,28),(30,40),(35,47),(40,54)):
            a,b,idb,zb=s.render((0,y,z),(0,0,-3),40,240,135,ss=1,raw=True);q=(idb>=0)&(zb<np.hypot(y,z+3)*.6);p.append(round(float(q.mean()),2))
            for i,c in zip(*np.unique(idb[q],return_counts=True)):C[s.names[i].split('_',1)[1][-30:-4]]+=round(c/q.size,2)
        o.append((p,[(x,round(float(v),2)) for x,v in C.most_common(3)]))
    return n,'位元',hex(bit),'缺位元',dict(cnt),'全部',dict(al),'\n   原',o[0],'\n   拿掉',o[1],'\n   名',[x.split('_',1)[1][13:-4] for x in sorted(hid)][:28]
if __name__=='__main__':
    with ProcessPoolExecutor(4) as e:
        for r in e.map(f,['DKOSHIEN','DNAGOYA','DOSAKA','DSEIBU','DAQUA','DCHIBA','DKOBE']):print(*r,flush=True)
