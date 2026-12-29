"""python 換城市.py CODE…  全部球場的環景換成芬威舊版城市景（OOTP Fenway 2003 天空盒，先超解析 2 倍），直接改 輸出/D、N（可重複執行）
樓底貼在仰角 LO0（預設讓樓根剛好藏在看台後面），天頂重畫成連續漸層（以前有一圈色差）"""
import sys,os;_a=sys.argv[1:];sys.argv=['x'];sys.path[:0]=[os.path.dirname(os.path.abspath(__file__))];from 清場調光 import *;import 城市景 as K,超解析 as UP
from PIL import Image
NG=1.75   # 夜景亮度（窗燈與大樓輪廓看得出來，天空不變）
def faces(ng):
    D,M,top=K.load('BOS',ng);o=[]
    for n in K.O:
        a=np.array(Image.open(f"{K.RT}{K.P['BOS']}/sky_box_{'night' if ng else 'day'}/{n}.webp").convert('RGB'));b=UP.up(a,2).astype('f4');b=(b+.35*(b-cv2.GaussianBlur(b,(0,0),1.4))).clip(0,255);o.append((255*(b/255)**.55*NG).clip(0,255) if ng else b)
    return o,M,top
def skyc(ed,ng):
    top,mid,hor=np.array([32,72,138.]),np.array([46,84,140.]),np.array([64,98,146.]);z=np.clip(ed/30,0,1)[...,None]
    return np.array([3,4,8.])+np.array([14,14,18.])*np.exp(-np.clip(ed,0,90)/9)[...,None] if ng else np.where(z<.4,hor+(mid-hor)*z/.4,mid+(top-mid)*(z-.4)/.6)
F={}
def one(f,c,ng):
    r=open(f,'rb').read();B=J.Body(r);m,p,v=domeof(B);i=B.ids(m)[0];im=B.img(i).copy();C=np.array([0,10,-45.]);q=p-C;R=np.linalg.norm(q,axis=1);el=np.degrees(np.arcsin(q[:,1]/R));uv=None
    for o_ in range(12,v.shape[1]-3,4):
        t=v[:,o_:o_+4].copy().view('<f2').astype(float)
        if np.isfinite(t).all() and t.min()>=0 and .9<t[:,1].max()<=1.01 and np.ptp(t[:,0])>.9:uv=t;break
    Y=uv[:,1]*2048;k=(Y<4*E.HS)&(el>-20)&(el<60);rr=Y[k]%E.HS;w=(rr>30)&(rr<450);fi=np.polyfit(rr[w],el[k][w],1);emax,emin=fi[1],fi[1]+fi[0]*E.HS;assert np.abs(np.polyval(fi,rr[w])-el[k][w]).max()<.2,c
    if ng not in F:F[ng]=faces(ng)
    L=F[ng];s,e2=K.plan(L[2]);e2=float(e2)
    if abs(e2-emax)>.1:
        z=np.where(el<=emax+.01,emin+(el-emin)*(e2-emin)/(emax-emin),e2+(el-emax)*(90-e2)/(90-emax));z=np.where(el<emin,el,z);h=np.hypot(q[:,0],q[:,2]);u=q[:,[0,2]]/np.maximum(h,1e-9)[:,None];n=np.c_[u[:,0]*np.cos(np.radians(z)),np.sin(np.radians(z)),u[:,1]*np.cos(np.radians(z))]*R[:,None]+C
        e=m['mesh'];k_,o,b,_=vb(B,e);v[:,:12]=n.astype('<f4').view(np.uint8).reshape(-1,12);b[o:o+v.size]=v.tobytes();B.gpu[k_]=bytes(b)
    im=K.paint(im,L,s,emin,e2,ng,E.W0,E.HS,E.clouds);h=2048-4*E.HS;ed=e2+(np.arange(h)-1.5)/112*(90-e2);im[4*E.HS:-8,:,:3]=skyc(ed.clip(e2,90),ng)[:-8,None]
    if not ng:g=im[...,:3].astype(float)*SKY;im[...,:3]=np.where(g>215,215+40*(1-np.exp(-(g-215)/40)),g).clip(0,255)
    im[-8:]=[0,0,0,255];B.setimg(i,im);b=B.done();assert len(b)==len(r);open(f,'wb').write(b);print(c,f[-14:],'仰角',round(emin,1),round(emax,1),'→',round(e2,1),flush=True)
if __name__=='__main__':
    for d in 'DN':
        for c in _a:one(f'{H}/輸出/{d}{ST[c][0]}.CHK',c,d=='N')
