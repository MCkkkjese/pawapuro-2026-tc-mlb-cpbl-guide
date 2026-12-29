"""python 提亮.py CODE…  接在 夜修 之後（改 $Z/燈/N*.CHK）：燈照不到的高處結構貼圖提亮；矮牆、廣告、地面不動。倍率環境變數 GN（預設 1.9）"""
import sys,os;src=open('/Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b/燈修.py').read().split("if __name__")[0];exec(src.replace("os.path.dirname(os.path.abspath(__file__))","'/Volumes/威中Mac/實況野球2026/libs/模式自訂/重做主程式_1228b'"))
import 清場調光 as Q
GN=float(os.environ.get('GN','1.9'))
def run3(c):
    s=ST[c][0];f=f'{Z}/燈/N{s}.CHK';b=open(f,'rb').read();N=J.Body(b);dome=Q.domeof(J.Body(open(f'輸出/N{s}.CHK','rb').read()))[0];U={}
    for m in N.M['mats']:
        e=m['mesh']
        if not e or e['stride'] not in(60,64,68):continue
        i=N.ids(m)[0];t=N.tdict(i);p=np.asarray(e['pos'],float).reshape(-1,3);T=np.asarray(e['tris']).reshape(-1,3)
        if not len(T):continue
        q=p[T]/(10 if np.abs(p).max()>900 else 1);a=np.linalg.norm(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]),axis=1)/2+1e-6;y=(q[...,1].mean(1)*a).sum()/a.sum()
        skip='_p01_' in e['name'] or '_p05_' in e['name'] or '_p00_' in e['name'] or m['off']==dome['off'];R=np.hypot(q[...,0].mean(1),q[...,2].mean(1)+20);dst=(R*a).sum()/a.sum();r=U.setdefault(i,[0,0,False,t,set(),0]);r[0]+=a.sum();r[1]+=y*a.sum();r[2]|=skip;r[5]+=dst*a.sum();r[4].add(e['name'][-26:])
    n=0;L=[];B_=[]
    for i,(a,ya,sk,t,nm,ds) in U.items():
        y=ya/a;ds/=a
        if sk or t['fmt']!=75 or y<6.:continue
        x=N.img(i);mu=x[...,:3][x[...,3]>60].mean() if (x[...,3]>60).any() else 255
        if ds>128 and y>12:   # 場外大樓：不提亮；亮色玻璃樓壓暗
            if mu>85 and not sk:
                z=x.astype(float);z[...,:3]*=70/mu;N.setimg(i,z.astype(np.uint8));B_.append((round(a),round(y),round(ds),round(mu)))
            continue
        if mu>135:continue
        g=1+(GN-1)*min(1,(y-6)/5)*min(1,(135-mu)/50);z=x.astype(float);z[...,:3]=np.where(z[...,:3]>0,z[...,:3]*g+4*(g-1),0);N.setimg(i,z.clip(0,235).astype(np.uint8) if False else np.concatenate([z[...,:3].clip(0,240),z[...,3:]],-1).astype(np.uint8));n+=1;L.append((round(a),round(y,1),round(mu),round(g,2)))
    o=N.done();open(f,'wb').write(o);L.sort(reverse=True);print(c,'提亮',n,'/',len(U),L[:5],'壓暗',B_[:6],'大小差',len(o)-len(b),flush=True)
if __name__=='__main__':
    for c in _a:run3(c)
