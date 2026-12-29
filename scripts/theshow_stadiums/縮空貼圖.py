"""python 縮空貼圖.py 上限MB CODE…  檔案超過上限時，把「縮一半再放大回來幾乎沒差」的貼圖減半（誤差最小的先），招牌、場地、天空不動。直接改 輸出/D、N"""
import sys,os;_a=sys.argv[1:];sys.argv=['x'];sys.path[:0]=[os.path.dirname(os.path.abspath(__file__))];from 清場調光 import *
def run(f,lim):
    r=open(f,'rb').read();B=J.Body(r);n=len(r);use={}
    for m in B.mats(''):
        for i in B.ids(m):use.setdefault(i,set()).add(m['mesh']['name'])
    L=[]
    for i in list(B.T):
        t=dict(B.T[i],**{k:B.tdict(i)[k] for k in('w','h')})
        if t['fmt']!=75 or t['w']!=t['h'] or t['w'] not in(1024,2048) or i not in use or any('p01_' in x or 'soto' in x for x in use[i]):continue
        im=B.img(i);s=t['w'];h=cv2.resize(im,(s//2,s//2),interpolation=cv2.INTER_AREA);b=cv2.resize(h,(s,s),interpolation=cv2.INTER_LINEAR);d=(b[...,:3].astype('f4')-im[...,:3])**2;e=float(np.sqrt(np.percentile(cv2.blur(d.mean(2),(32,32))[::8,::8],97)));L.append((e,i,s,h))
    L.sort(key=lambda x:x[0]/(4 if x[2]==2048 else 1)**.5);k=0;o=[]
    for e,i,s,h in L:
        if n<=lim*1e6:break
        M.bigimg(B,i,h);n-=s*s*.996;k+=1;o.append((s,round(e,1)))
    b=B.done();open(f+'.tmp','wb').write(b);os.replace(f+'.tmp',f);print(os.path.basename(f),round(len(r)/1e6),'→',round(len(b)/1e6),'減半',k,'張 (原邊長,誤差)',o,flush=True)
if __name__=='__main__':
    for c in _a[1:]:
        for d in 'DN':run(f'{H}/輸出/{d}{ST[c][0]}.CHK',float(_a[0]))
