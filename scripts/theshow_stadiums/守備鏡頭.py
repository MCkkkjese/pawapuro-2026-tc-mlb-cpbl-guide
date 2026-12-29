"""python 守備鏡頭.py [原廠|我們] CHK…  比賽中的真實跟球鏡頭（反組譯主程式 0x2c5e24c/0x2c5e678、0x2c675d8、0x2a78530 得到）
跟球：位置 (球x, 35, 球z+50~55) 看球，視角 20.5~24.7 度。側邊：固定 (24.46,13.05,19.98) 看球，視角 500/(距離公尺) 度
量：畫面中本來看得到場地的像素，有多少被看台／觀眾蓋住；球本身有沒有被蓋住"""
import sys,os,ctypes,struct,re,numpy as np;H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H,H+'/../球場預覽',H+'/../球場工具v2',H+'/../libs']
import scene as SC,gds
L=ctypes.CDLL(H+'/../球場工具v2/鏡頭檢查_1222/ras.dylib');vp=ctypes.c_void_p;L.ras.argtypes=[vp,ctypes.c_int,vp,vp,vp,ctypes.c_float,ctypes.c_int,ctypes.c_int,ctypes.c_int,vp,vp]
def ras(T,c,t,fov,W=160,Hh=90):
    f=np.subtract(t,c).astype(float);f/=np.linalg.norm(f);r=np.cross(f,[0,1,0]);r/=max(np.linalg.norm(r),1e-9);R=np.ascontiguousarray(np.stack([r,np.cross(r,f),f]),'<f4');c=np.ascontiguousarray(c,'<f4');i=np.full((Hh,W),-1,'<i4');z=np.empty((Hh,W),'<f4');L.ras(T.ctypes.data,len(T),None,c.ctypes.data,R.ctypes.data,Hh/2/np.tan(np.radians(fov)/2),W,Hh,0,i.ctypes.data,z.ctypes.data);return i,np.where(i>=0,z,1e9)
class G:   # 只讀形狀，不解貼圖（省記憶體）
    def __init__(s,raw,sp=None):
        d=SC.dec;SC.dec=lambda *a:np.full((4,4,4),255,np.uint8)
        try:q=SC.Scene(raw,sp)
        finally:SC.dec=d
        V=q.V[...,:3].astype('<f4') if q.V.ndim==3 else q.V.reshape(-1,3,q.V.shape[-1])[...,:3].astype('<f4');m=q.mt;s.names=np.array(q.names,object);s.tn=np.array(q.tn,object);cu=np.array(q.cu+[False]*(len(q.names)-len(q.cu)));p=np.array(['_p01_' in n for n in q.names]);cr=np.array([n=='觀眾' for n in q.names]);far=np.array(['_p00_' in n for n in q.names])
        g=p[m];s.F=np.ascontiguousarray(V[g]);k=~g&~far[m];s.V=np.ascontiguousarray(V[k]);s.m=m[k];s.cu=cu[s.m];s.cr=cr;s.n=np.cross(s.V[:,1]-s.V[:,0],s.V[:,2]-s.V[:,0])
    def see(s,c,t,fov,**k):
        a=~s.cu|(((np.asarray(c,'f4')-s.V[:,0])*s.n).sum(1)>0);T=np.ascontiguousarray(s.V[a]);i,z=ras(T,c,t,fov,**k);_,zf=ras(s.F,c,t,fov,**k);m=s.m[a];f=zf<1e8;b=f&(z<zf*.985);return f,b,np.where(b,m[np.maximum(i,0)],-1)
def cams():
    o=[]
    for sg,nm in((-1,'左'),(1,'右')):
        for d in(20,35,50,65,80,92):
            x=d*.7071
            for off,l in((0,'線上'),(5,'界外5m')):o.append((f'{nm}邊線{d}{l}',(sg*(x+off*.7071),0,-x+off*.7071)))
    for x,z in((0,-41),(0,-90),(-30,-75),(30,-75),(-14,2),(14,2),(0,10)):o.append((f'({x},{z})',(x,0,z)))
    return o
def main(raw,sp,lab,ver=1):
    g=G(raw,sp);R=[];W={}
    for n,b in cams():
        for k,c,t,fov in(('跟球',(b[0],35,b[2]+53),(b[0],1,b[2]),23.),('側邊',(24.46,13.05,19.98),b,None)):
            if fov is None:fov=float(np.clip(500/max(np.linalg.norm(np.subtract(b,c)),1),4,60))
            f,h,m=g.see(c,t,fov);v=h.sum()/max(f.sum(),1) if f.mean()>.05 else 0;cy,cx=45,80;ball=h[cy-4:cy+5,cx-4:cx+5].mean();R.append((k,n,round(float(v),2),round(float(ball),2)))
            for i,q in zip(*np.unique(m[m>=0],return_counts=True)):a='觀眾' if g.cr[i] else re.search(r'_(p\d\d)_',g.names[i])[1];W[k,a]=W.get((k,a),0)+q/m.size
    for k in('跟球','側邊'):
        r=[x for x in R if x[0]==k];print(lab,k,'平均蓋住',round(np.mean([x[2] for x in r]),3),'球被蓋住',sum(x[3]>.5 for x in r),'/',len(r),'最糟',sorted([(x[2],x[1],x[3]) for x in r],reverse=True)[:4],{a:round(v/len(r),3) for (q,a),v in W.items() if q==k},flush=True)
    return R
SPN={v[0]:v[1] for v in SC.SL.values()}
if __name__=='__main__':
    for n in sys.argv[2:]:
        try:
            if sys.argv[1]=='我們':raw=open(f'{H}/輸出/{n}.CHK','rb').read();q=f'{H}/輸出/SPECT_{n[1:]}.CHK';sp=open(q,'rb').read() if os.path.exists(q) else None
            else:raw=gds.raw(n+'.CHK',0);sp=None
            main(raw,sp,n)
        except Exception as e:print(n,'錯',repr(e)[:150])
