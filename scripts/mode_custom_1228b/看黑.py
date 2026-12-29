exec(open('解燈.py').read().split("\nif __name__")[0])
c=_c[0];z0,z1=float(_c[1]),float(_c[2])
for f in(f'燈備/N{ST[c][0]}.CHK',f'{H}/輸出/D{ST[c][0]}.CHK'):
    B=SB(f);print(f[-14:]);L=[]
    for m in B.M['mats']:
        e=m['mesh']
        if not e or e['stride'] not in(60,64,68):continue
        p=vb(B,e)[3][:,:12].copy().view('<f4').astype(float);t=np.asarray(e['tris']).reshape(-1,3);q=p[t];k=q.mean(1);a=np.linalg.norm(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]),axis=1)/2;g=(k[:,2]<z1)&(k[:,2]>z0)&(np.abs(k[:,0])<70)&(k[:,1]>-3)&(k[:,1]<14)
        if a[g].sum()<20:continue
        i=B.ids(m)[0];x=B.img(i) if B.tdict(i)['fmt']==75 else None;v=vb(B,e)[3];uv=v[:,24:28].copy().view('<f2').astype(float)[t[g]].mean(1)%1
        col=None
        if x is not None:S=x.shape[0];col=np.average(x[(uv[:,1]*S).astype(int)%S,(uv[:,0]*S).astype(int)%S].astype(float),axis=0,weights=a[g]+1e-6).round().tolist()
        L.append((round(a[g].sum()),e['name'][e['name'].find('_p'):][:34],k[g].min(0).round().tolist(),k[g].max(0).round().tolist(),'取色',col,[B.T[j]['name'][-22:] for j in B.ids(m)][0]))
    L.sort(key=lambda l:-l[0])
    for l in L[:12]:print('  ',l)
