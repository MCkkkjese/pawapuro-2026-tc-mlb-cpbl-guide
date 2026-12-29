"""開「背面不畫」前後，從場內各視角看，哪些畫面變掉（>10m 的看台、屋頂不見就會列出）"""
import sys,collections;sys.path[:0]=['.','../libs','../球場預覽','../球場工具v2'];import numpy as np,scene as SC
from concurrent.futures import ProcessPoolExecutor
C=[('本壘看中外',(0,1.7,3),(0,8,-120)),('投手看本壘',(0,2,-18),(0,9,30)),('中外看本壘',(0,6,-100),(0,10,20)),('左外看一壘側',(-55,3,-60),(50,10,0)),('右外看三壘側',(55,3,-60),(-50,10,0)),('轉播中外高',(8,16,-125),(0,2,0)),('一壘側高',(45,18,5),(-20,2,-60)),('三壘側高',(-45,18,5),(20,2,-60))]
def f(n):
    s=SC.Scene(open(f'輸出/{n}.CHK','rb').read());o=[];W=collections.Counter()
    for l,c,t in C:
        s.cull=False;_,_,a,za=s.render(c,t,60,320,180,ss=1,raw=True);s.cull=True;_,_,b,zb=s.render(c,t,60,320,180,ss=1,raw=True)
        q=(a>=0)&(zb>za*1.02+.3);e=q&(b<0);o.append((l,round(float(q.mean())*100,1),round(float(e.mean())*100,1)))
        for i,k in zip(*np.unique(a[q],return_counts=True)):W[s.names[i].split('_',1)[1][:-4][-34:]]+=round(k/q.size*100,1)
    return n,o,[(x,round(float(v),1)) for x,v in W.most_common(4)]
if __name__=='__main__':
    with ProcessPoolExecutor(5) as e:
        for n,o,w in e.map(f,sys.argv[1:]):print(n,' '.join(f'{l}{a}/{b}' for l,a,b in o),w,flush=True)
