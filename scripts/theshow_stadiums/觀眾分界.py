"""日職原廠：觀眾座位離哪一組看台（p02 內野／p03 外野）最近，拿來反推遊戲用哪個角度藏觀眾"""
import re,struct,numpy as np,gds
from 守備鏡頭 import G,SPN
def near(P,S,h=1.5):   # 格子找最近點（沒有 scipy）
    f=lambda a:np.floor(a/h).astype(np.int64);ky=lambda c:(c[:,0]+4000)*10**8+(c[:,1]+4000)*10**4+c[:,2]+4000
    k=ky(f(P));o=np.argsort(k);k=k[o];P=P[o];D=np.full(len(S),9.);I=np.zeros(len(S),int);c=f(S)
    for dx in(-1,0,1):
        for dy in(-1,0,1):
            for dz in(-1,0,1):
                q=ky(c+[dx,dy,dz]);a=np.searchsorted(k,q);b=np.searchsorted(k,q,'right')
                for j in range(min(int((b-a).max()),60)):
                    m=a+j<b;x=np.minimum(a+j,len(P)-1);d=np.where(m,np.linalg.norm(P[x]-S,axis=1),9.);w=d<D;D[w]=d[w];I[w]=o[x[w]]
    return D,I
R=[]
for n in 'DKOSHIEN DHIROSHIMA DJINGU DTOKYO DYOKOHAMA DNAGOYA DSEIBU DCHIBA DMIYAGI DOSAKA'.split():
    s=SPN.get(n[1:])or{'KOSHIEN':'KS','TOKYO':'TK','HIROSHIMA':'HR','JINGU':'JG','YOKOHAMA':'YH','NAGOYA':'NG','SEIBU':'SB','CHIBA':'CB','MIYAGI':'MG','OSAKA':'OS'}.get(n[1:])
    try:b=gds.raw('SPECT%s.CHK'%s,0)
    except Exception as e:print(n,s,'無觀眾檔',repr(e)[:60]);continue
    nb,ns=struct.unpack_from('<HH',b,0x64);S=np.frombuffer(b,'<f4',ns*7,0x6c+nb*0x8c).reshape(ns,7)[:,:4].astype(float)
    g=G(gds.raw(n+'.CHK',0));p=np.array([re.search(r'_(p\d\d)_',x)[1] for x in g.names])[g.m];k=np.isin(p,['p02','p03'])
    u=np.random.RandomState(1).dirichlet([1,1,1],8);P=np.einsum('ij,kjl->kil',u,g.V[k]).reshape(-1,3).astype(float);q=np.repeat(p[k]=='p03',8);d,i=near(P,S[:,:3]);ok=d<1.5;y=q[i][ok];s_=S[ok]
    if ok.sum()<200:print(n,s,'可比太少');continue
    o=[]
    for nm,v in [('方位z中心%d'%c,np.abs(np.degrees(np.arctan2(s_[:,0],-(s_[:,2]-c))))) for c in(0,-20,-30,-40,-55,-70)]+[('面向',np.abs(np.degrees(np.arctan2(np.sin(s_[:,3]),-np.cos(s_[:,3])))))]:
        for t in(45,50,55,60,70,80,90,100,110,120,125,130):
            for sg in(1,-1):o.append((round(float(((sg*v<sg*t)==y).mean()),3),nm,t,sg))
    R.append(o);print(n,s,'座位',len(S),'可比',int(ok.sum()),'外野占',round(float(y.mean()),2),sorted(o,reverse=True)[:4],flush=True)
A=[(round(float(np.mean([o[j][0] for o in R])),3),)+R[0][j][1:] for j in range(len(R[0]))];print('全部平均',sorted(A,reverse=True)[:12])
