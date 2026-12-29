exec(open('解燈.py').read().split("\nif __name__")[0]);exec(open('base.py').read())
import collections
S=collections.defaultdict(list)
for s in('KOSHIEN','JINGU','YOKOHAMA','CHIBA','MIYAGI','HIROSHIMA'):
    B_=J.Body(rd0([e for e in E if e[0]=='N'+s+'.CHK'][0]));T={i:t['name'] for i,t in B_.T.items()}
    ng={}
    for i,n in T.items():
        if n.endswith('_ngt.tsr') and B_.tdict(i)['fmt'] in(73,69):
            k=[c for c in('alpha_infield','alpha_outfield','stairs_infield','stairs_outfield','bench_1st','bench_3rd','infield','outfield','ground','soto') if c in n]
            if k:ng[(k[0],B_.tdict(i)['fmt'])]=lm(B_,i,'bc6' if B_.tdict(i)['fmt']==73 else 'bc4')[...,0 if B_.tdict(i)['fmt']==69 else slice(0,3)]
    if s=='KOSHIEN':print(sorted(ng),{k:B_.b and None for k in ()})
    for m in B_.M['mats']:
        e=m['mesh']
        if not e or e['stride']!=60:continue
        L=[i for i in B_.ids(m) if B_.tdict(i)['fmt']==73]
        if not L:continue
        n=T[L[0]];k=[c for c in('alpha_infield','alpha_outfield','stairs_infield','stairs_outfield','bench_1st','bench_3rd','infield','outfield','ground','soto') if c in n]
        if not k or (k[0],73) not in ng:continue
        v=vb(B_,e)[3];p=v[:,:12].copy().view('<f4');N_=v[:,12:24].copy().view('<f4');u=v[:,28:32].copy().view('<f2').astype(float);t=np.asarray(e['tris']).reshape(-1,3)
        if p[:,1].min()<-100:continue
        q=p[t];a=np.linalg.norm(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]),axis=1)/2;uc=u[t].mean(1);c=q.mean(1);nn=N_[t].mean(1)
        g=ng[(k[0],73)];h,w=g.shape[:2];x=(uc[:,0]*w).astype(int)%w;y=(uc[:,1]*h).astype(int)%h;l=g[y,x].astype(float).mean(-1);z=ng.get((k[0],69));zz=z[(uc[:,1]*z.shape[0]).astype(int)%z.shape[0],(uc[:,0]*z.shape[1]).astype(int)%z.shape[1]].astype(float) if z is not None else l*0
        S[k[0]].append(np.c_[a,l,zz,c,nn])
np.savez('cz/原廠光.npz',**{k:np.concatenate(v) for k,v in S.items()})
def wq(v,w,qs):
    o=np.argsort(v);c=np.cumsum(w[o]);return [round(float(v[o][np.searchsorted(c,q*c[-1])])) for q in qs]
for k,v in S.items():
    d=np.concatenate(v);print(k,'面積',round(d[:,0].sum()),'lm',wq(d[:,1],d[:,0],(.1,.25,.5,.75,.9)),'ls',wq(d[:,2],d[:,0],(.1,.5,.9)))
    toC=-(d[:,3:6]*[1,0,1]+[0,0,20]);f=(d[:,6:9]*toC).sum(1)/np.maximum(np.linalg.norm(toC,axis=1),1)
    for nm,m in(('朝上',d[:,7]>.7),('朝場內立面',(abs(d[:,7])<.4)&(f>.5)),('背場立面',(abs(d[:,7])<.4)&(f<-.5)),('朝下',d[:,7]<-.7)):
        if m.sum()>20:print('   ',nm,wq(d[m,1],d[m,0],(.1,.25,.5,.75,.9)),'ls',wq(d[m,2],d[m,0],(.5,)))
