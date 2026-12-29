"""python 環景底黑.py CODE…  城市環景在地平線以下（仰角 -2°～-5° 漸層）塗黑：側邊鏡頭看到底板外面時不再是灰的。直接改 輸出/D、N（可重複執行）"""
import sys,os;_a=sys.argv[1:];sys.argv=['x'];sys.path[:0]=[os.path.dirname(os.path.abspath(__file__))];from 清場調光 import *;import 環境 as E
def low(B):
    m,p,v=domeof(B);i=B.ids(m)[0];im=B.img(i).copy();C=np.array([0,10,-45.]);q=p-C;el=np.degrees(np.arcsin(q[:,1]/np.linalg.norm(q,axis=1)));ok=0
    for o_ in range(12,v.shape[1]-3,4):
        t=v[:,o_:o_+4].copy().view('<f2').astype(float)
        if np.isfinite(t).all() and t.min()>=0 and .9<t[:,1].max()<=1.01 and np.ptp(t[:,0])>.9:ok=1;break
    assert ok;Y=t[:,1]*2048;k=(Y<4*E.HS)&(el>-20)&(el<12);r=Y[k]%E.HS;w=(r>200)&(el[k]<8);o=np.argsort(r[w]);e_=np.interp(np.arange(E.HS),r[w][o],el[k][w][o]);f=np.clip((e_+5)/3,0,1);f[:200]=1;assert f[-1]==0 and f[300]==1,(f[-1],f[300])
    for g in range(4):im[g*E.HS:(g+1)*E.HS,:,:3]=(im[g*E.HS:(g+1)*E.HS,:,:3]*f[:,None,None]).round()
    B.setimg(i,im);return int((f<1).sum())
if __name__=='__main__':
    for c in _a:
        for d in 'DN':
            f=f'{H}/輸出/{d}{ST[c][0]}.CHK';r=open(f,'rb').read();B=J.Body(r);n=low(B);b=B.done();assert len(b)==len(r);open(f,'wb').write(b);print(c,d,'塗黑列',n,flush=True)
