"""用 Mac 內建超解析（VideoToolbox）放大貼圖：RGB 三個通道各當一張灰階，切 256 小塊（帶重疊）→ 2 倍；四倍＝做兩次"""
import subprocess,os,tempfile,numpy as np,cv2,hashlib
H=os.path.dirname(os.path.abspath(__file__));C=H+'/超解析快取'
def x2(a,T=256,p=16):
    h,w,n=a.shape;s=T-2*p;b=cv2.copyMakeBorder(a,p,p+s,p,p+s,cv2.BORDER_REPLICATE).reshape(h+2*p+s,w+2*p+s,n);ps=[(y,x) for y in range(0,h,s) for x in range(0,w,s)]
    t=np.concatenate([b[y:y+T,x:x+T].transpose(2,0,1) for y,x in ps])
    with tempfile.TemporaryDirectory() as d:
        t.tofile(d+'/a');r=subprocess.run([H+'/ll',d+'/a',d+'/b',str(T),str(T),str(len(t))],capture_output=True,text=True)
        if not os.path.exists(d+'/b'):raise RuntimeError(r.stderr[-300:])
        q=np.fromfile(d+'/b','u1').reshape(len(ps),n,T*2,T*2)
    o=np.zeros((h*2+2*s,w*2+2*s,n),'u1')
    for (y,x),z in zip(ps,q):o[y*2:y*2+2*s,x*2:x*2+2*s]=z.transpose(1,2,0)[2*p:2*p+2*s,2*p:2*p+2*s]
    return o[:h*2,:w*2]
def up(im,k):
    """im RGBA u1，k=2 或 4；結果快取"""
    if k<2:return im.copy()
    os.makedirs(C,exist_ok=True);f=f'{C}/{hashlib.md5(im.tobytes()+bytes(str((im.shape,k)),"ascii")).hexdigest()}.npy'
    if os.path.exists(f):return np.load(f)
    a=im
    for _ in range(int(np.log2(k))):a=x2(a)
    np.save(f,a);return a
