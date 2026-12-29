"""python 切鏡比原廠.py i/n → 改過的每一段，比「原廠／現在／新找的」三種在 25 座的平均分數，取最好的（$Z/fix_{5+i}.pkl 蓋過前面的）"""
import sys;arg=sys.argv[1];sys.argv=['x','無'];exec(open('切鏡.py').read().split("if m=='掃':")[0]);i,n=map(int,arg.split('/'));O={}
for p in glob.glob(Z+'/fix_[0-4].pkl'):O.update(pickle.load(open(p,'rb')))
J=[(k,a,b) for k in B if not np.array_equal(A[k],B[k]) or any(q[0]==k for q in O) for a,b in segs(B[k]) if (k,a,b) in O or not np.array_equal(A[k][a:b],B[k][a:b])];S={};uq={}
for q in J:uq.setdefault(A[q[0]][q[1]:q[2]].tobytes()+B[q[0]][q[1]:q[2]].tobytes(),[]).append(q)
Q=list(uq.values());C=[os.path.basename(f)[:-4] for f in sorted(glob.glob(Z+'/geo/*.npz'))];V={x[0]:[] for x in Q}
def var(q):
    k,a,b=q;v=dict(原=A[k][a:b],現=B[k][a:b])
    if q in O:v['新']=O[q]
    if A[k][a:b][:,4].mean()>45:g=A[k][a:b].copy();g[:,1]+=90;g[:,4]+=54;v['原高']=g
    return v
W={x[0]:{t:0. for t in var(x[0])} for x in Q}
for c in C[i::n]:
    if c in JP:continue
    g=Geo(c)
    for x in Q:
        k,a,b=x[0];js=[j-a for j in pick(a,b)];v=var(x[0])
        for t,F in v.items():
            w=0
            for mir in(1,-1):
                G=g.box(*span(F,js,mir))
                if len(G[0]):w=max([w]+[sc(hit(G,F[j],mir)) for j in js])
            W[x[0]][t]+=w/25
pickle.dump((W,Q),open(f'{Z}/cmpA_{i}.pkl','wb'));print(len(Q),'段 完成')
