import sys;_c=sys.argv[1:];sys.argv=['x']
exec(open('提亮.py').read().split("\nif __name__")[0]);os.chdir(Z)
import cv2
for c in _c:
    N=J.Body(open(f'{Z}/燈備/N{ST_[c]}.CHK' if 0 else f'{Z}/燈備/N{ST[c][0]}.CHK','rb').read());L=[]
    for m in N.M['mats']:
        e=m['mesh']
        if not e or e['stride'] not in(60,64,68):continue
        i=N.ids(m)[0];t=N.tdict(i)
        if t['fmt']!=75:continue
        p=np.asarray(e['pos'],float).reshape(-1,3);T=np.asarray(e['tris']).reshape(-1,3);q=p[T]/(10 if np.abs(p).max()>900 else 1);a=np.linalg.norm(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]),axis=1)/2;R=np.hypot(q[...,0].mean(1),q[...,2].mean(1))
        if not a.sum()>0:continue
        x=N.img(i)[...,:3].astype(float);f=(R>110)&(q[...,1].mean(1)>15)
        L.append((round(float(a[f].sum())),i,e['name'][-36:],round(float((q[...,1].mean(1)*a).sum()/a.sum())),round(float((R*a).sum()/a.sum())),x.mean((0,1)).round().tolist(),t['w'],round(float(np.percentile(x.max(2),98)))))
    L.sort(reverse=True);print(c)
    for l in L[:9]:print('  ',l)
    cv2.imwrite('m.jpg',np.hstack([cv2.resize(N.img(l[1])[...,2::-1],(300,300)) for l in L[:6]]))
