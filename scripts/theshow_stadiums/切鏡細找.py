"""python 切鏡細找.py i/n → 切鏡.py 掃 之後仍被擋（>.1）的段落：每 15 度、多種仰角與距離細找，壓低「最糟的那座」；日職不可比原廠差 → $Z/fine_i.pkl
python 切鏡細找.py 寫 → 套到 輸出/鏡頭"""
import sys;arg=sys.argv[1];sys.argv=['x','無'];exec(open('切鏡.py').read().split("if m=='掃':")[0])
def dev(G,O,js):
    """和原廠鏡頭水平角度差幾度（轉太多會拍到背面）"""
    f=lambda F:np.arctan2(F[js][:,0]-F[js][:,3],F[js][:,2]-F[js][:,5]);d=np.degrees(np.abs((f(G)-f(O)+np.pi)%(2*np.pi)-np.pi));return float(np.median(d))
if arg!='寫':
    i,n=map(int,arg.split('/'));R={}
    for p in glob.glob(Z+'/cut_?.pkl'):R.update(pickle.load(open(p,'rb')))
    S={}
    for (k,a,b,c),w in R.items():S.setdefault((k,a,b),{})[c]=w
    uq={}
    for q,v in S.items():
        if max(v.values())>.1:uq.setdefault(B[q[0]][q[1]:q[2]].tobytes(),[]).append(q)
    Q=sorted(uq.values(),key=lambda x:-max(S[x[0]].values()))[i::n];CS=[os.path.basename(f)[:-4] for f in glob.glob(Z+'/geo/*.npz')];O={}
    C={}
    for L_ in Q:
        k,a,b=L_[0];js=[j-a for j in pick(a,b)];cand=[]
        for bi,N in enumerate((B[k][a:b],A[k][a:b])):
            for y in range(-180,180,15):
                for p in(-12,0,10,20,32,45):
                    for z_ in(1,.8,.6,.45,.33):
                        if z_<1 and np.linalg.norm(N[0,:3]-N[0,3:6])/10*z_<2.:continue
                        G=turn(N,y,p,z_);w=dev(G,A[k][a:b],js);cand.append(((max(0,w-30)/90)**2*.12+abs(p)/900+(1-z_)*.03+bi*.005,(bi,y,p,z_,'離原廠',round(w)),G))
        cand.sort(key=lambda x:x[0]);w=dev(B[k][a:b],A[k][a:b],js);cand.insert(0,((max(0,w-30)/90)**2*.12,('現行','離原廠',round(w)),B[k][a:b]));C[L_[0]]=(js,cand,np.zeros(len(cand)),np.zeros(len(cand)),np.zeros(len(cand)))
    for c in sorted(CS,key=lambda c:c in JP):
        g=Geo(c)
        for L_ in Q:
            k,a,b=L_[0];js,cand,mx,av,jp=C[L_[0]];al=np.concatenate([x[2][js] for x in cand]+[A[k][a:b][js]]);sub={mir:g.box(*span(al,slice(None),mir,1.)) for mir in(1,-1)};f=lambda G:max(sc(hit(sub[mir],G[j],mir)) for mir in(1,-1) for j in js)
            if c in JP:o0=f(A[k][a:b])
            for t in range(len(cand)):
                if t and (mx[t]>max(.3,mx[0]) or jp[t]>.05):continue
                v=f(cand[t][2])
                if c in JP:jp[t]=max(jp[t],v-o0-.03)
                else:mx[t]=max(mx[t],v);av[t]+=v/25
    for L_ in Q:
        js,cand,mx,av,jp=C[L_[0]];s=[max(0,m-.05)+a+3*max(0,j)+x[0] for m,a,j,x in zip(mx,av,jp,cand)];t=int(np.argmin(s));print(L_[0],[(c_,round(w_,2)) for c_,w_ in sorted(S[L_[0]].items(),key=lambda e:-e[1])[:4]],'現行離原廠',cand[0][1][2] if t else '','同段',len(L_),'最糟',round(mx[0],2),'→',round(mx[t],2),'平均',round(av[0],3),'→',round(av[t],3),'日職差',round(jp[0],2),round(jp[t],2),cand[t][1],flush=True)
        if t:
            for q in L_:O[q]=np.ascontiguousarray(cand[t][2],'<f4')
    pickle.dump(O,open(f'{Z}/fine_{i}.pkl','wb'))
else:
    O={}
    for p in glob.glob(Z+'/fine_?.pkl'):O.update(pickle.load(open(p,'rb')))
    import rdblib;ri=rdblib.RdiIndex()
    for (k,a,b),G in O.items():
        f,nm=k.split(':');p=f'{U.H}/輸出/鏡頭/{f}.CHK';d=bytearray(open(p,'rb').read() if os.path.exists(p) else ri.read_chk(f+'.CHK')[1]);n0=len(d);q=d.find(nm.encode()+b'CAM\0\0');n,=struct.unpack_from('<I',d,q+16);assert b<=n and len(G)==b-a;d[q+20+a*28:q+20+b*28]=G.tobytes();assert len(d)==n0;open(p,'wb').write(d)
    print('改',len(O),'段')
