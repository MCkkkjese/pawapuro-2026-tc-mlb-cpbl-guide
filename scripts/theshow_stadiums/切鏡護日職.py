"""python 切鏡護日職.py 掃 → 改過的每一段密集取樣（每段最多 11 格），列出日職 12 座比原廠多擋超過 4% 的段（$Z/jpbad.pkl）
python 切鏡護日職.py i/n → 重找：日職不可比原廠多擋（硬條件，原廠位置永遠在候選裡），再求大聯盟最糟的那座最好 → $Z/fine_i.pkl；之後用 切鏡細找.py 寫"""
import sys;arg=sys.argv[1];sys.argv=['x','無'];exec(open('切鏡.py').read().split("if m=='掃':")[0]);exec(open('切鏡細找.py').read().split("def dev(")[1].join(["def dev(",""]).split("if arg!=")[0])
P=[os.path.basename(f)[:-4] for f in glob.glob(Z+'/geo/*.npz')];ML=[c for c in P if c not in JP]
def dj(k,a,b,m=11):
    j=np.unique(np.linspace(a,b-1,min(m,b-a)).round().astype(int));return [int(x) for x in j if U.ok(A[k][x:x+1])[0] or U.ok(B[k][x:x+1])[0]]
def cmp(g,k,js,N,O=None):
    al=np.concatenate([N,O]) if O is not None else N;v=0
    for mir in(1,-1):
        s=g.box(*span(al,slice(None),mir,1.))
        for i in range(len(N)):v=max(v,(hit(s,N[i],mir)[0]-hit(s,O[i],mir)[0]) if O is not None else sc(hit(s,N[i],mir)))
    return v
def seg2(F):
    """太短的切段（<9 格＝快速運鏡，不是切鏡）併進前一段，避免只改幾格造成畫面跳動"""
    o=[]
    for a,b in segs(F):
        if o and (b-a<9 or o[-1][1]-o[-1][0]<9):o[-1]=(o[-1][0],b)
        else:o.append((a,b))
    return o
def seg3(F):
    """真正的切鏡點（照原廠位移判斷：比前後幾格大得多才算），連續運鏡不拆"""
    st=np.linalg.norm(np.diff(F[:,:3],axis=0),axis=1)/10;tt=np.linalg.norm(np.diff(F[:,3:6],axis=0),axis=1)/10;c=[0]
    for x,lim in((st,.8),(tt,2.5)):
        for i in range(len(x)):
            nb=max([x[j] for j in range(max(0,i-3),min(len(x),i+4)) if j!=i] or [0])
            if x[i]>3*nb+lim:c.append(i+1)
    c=sorted({*c,len(F)});return [(a,b) for a,b in zip(c,c[1:])]
def fast(G,O):
    """鏡頭每格移動（公尺）比原廠多出多少＝被轉角放大成亂飛"""
    f=lambda F:np.linalg.norm(np.diff(F[:,:3],axis=0),axis=1).max()/10 if len(F)>1 else 0
    return max(0,f(G)-f(O)*1.5-.25)
if arg.startswith('密'):
    i,n=map(int,arg[1:].split('/'));J=[(k,a,b) for k in B for a,b in seg2(B[k]) if b-a>8];R={}
    for c in ML[i::n]:
        g=Geo(c);x=0
        for q in J:
            k,a,b=q;js=dj(k,a,b,7)
            if not js:continue
            v=cmp(g,k,js,B[k][js])
            if v>.12:R.setdefault(q,{})[c]=round(v,2);x+=1
        print(c,'密集>.12',x,flush=True)
    pickle.dump(R,open(f'{Z}/mlbad_{i}.pkl','wb'))
elif arg=='掃':
    J=[(k,a,b) for k in B if not np.array_equal(A[k],B[k]) for a,b in seg2(B[k]) if not np.array_equal(A[k][a:b],B[k][a:b])];R={};print('改過的段',len(J))
    for c in JP:
        g=Geo(c)
        for q in J:
            k,a,b=q;js=dj(k,a,b)
            if not js:continue
            v=cmp(g,k,js,B[k][js],A[k][js])
            if v>.04:R.setdefault(q,{})[c]=round(v,2)
    for q,v in R.items():print(q,v)
    pickle.dump(R,open(Z+'/jpbad.pkl','wb'))
elif arg=='整支':   # ONLY 指定的連續運鏡：整支當一段找
    P_={}
    for x in os.environ['ONLY'].split():
        k,f=x.split('@');P_.update({(k,a,b):{} for a,b in seg3(A[k]) if a<=int(f)<b})
    print(list(P_));pickle.dump(P_,open(Z+'/jpbad.pkl','wb'))
    for p in glob.glob(Z+'/mlbad_?.pkl'):os.rename(p,p+'.old')
else:
    i,n=map(int,arg.split('/'));R=pickle.load(open(Z+'/jpbad.pkl','rb'));uq={}
    for p in glob.glob(Z+'/mlbad_?.pkl'):
        for q,v in pickle.load(open(p,'rb')).items():
            if max(v.values())>.15:R.setdefault(q,{}).update(v)
    for q in R:uq.setdefault(A[q[0]][q[1]:q[2]].tobytes()+B[q[0]][q[1]:q[2]].tobytes(),[]).append(q)
    ON=[x.split('@')[0] for x in os.environ.get('ONLY','').split()];Q=[x for x in sorted(uq.values(),key=str) if not ON or x[0][0].split(':')[0] in ON or x[0][0] in ON][i::n];O={};GE={c:Geo(c) for c in P}
    for L_ in Q:
        k,a,b=L_[0];js=dj(k,a,b,int(os.environ.get('NF','11')));js3=dj(k,a,b,13) or js;cd=[]
        for bi,N in enumerate((A[k][a:b],B[k][a:b])):
            for y in range(-105,106,15):
                for p in [x for x in(0,6,12,20,30) if x<=float(os.environ.get('PMAX','30'))]:
                    for z_ in(1,.7,.45,.3):
                        if z_<1 and np.linalg.norm(N[0,:3]-N[0,3:6])/10*z_<2.:continue
                        G=turn(N,y,p,z_) if (y,p,z_)!=(0,0,1) else N.copy();w=dev(G,A[k][a:b],[x-a for x in js]);cd.append((fast(G,A[k][a:b])*3+abs(y)*2e-4+bi*.002+(max(0,w-30)/90)**2*.12+(p/45)**2*.2+p/900+(1-z_)*.03,(('原廠','現行')[bi],y,p,z_,round(w)),np.ascontiguousarray(G,'<f4')))
        t3=[x-a for x in js3];ta=[x-a for x in js];S=[]
        for pn,t,G in cd:
            j=0
            for c in sorted(JP,key=lambda c:-R[L_[0]].get(c,0)):
                j=max(j,cmp(GE[c],k,js,G[ta],A[k][js]))
                if j>.04:break
            if j<=.04 or t[:4]==('原廠',0,0,1):S.append([pn,t,G,0.,0.])
        lim=9
        for x in sorted(S,key=lambda x:x[0]):
            w=u=0
            for c in ML:
                v=cmp(GE[c],k,js3,x[2][t3]);w=max(w,v);u+=v/25
                if x[0]+max(0,w-.05)+u>lim:break
            x[3],x[4]=w,u;lim=min(lim,x[0]+max(0,w-.05)+u)
        x=min(S,key=lambda x:x[0]+max(0,x[3]-.05)+x[4]);w0=[cmp(GE[c],k,js3,B[k][js3]) for c in ML]
        print(L_[0],len(L_),{c:v for c,v in R[L_[0]].items() if c in JP},'大聯盟最糟',round(max(w0),2),'→',round(x[3],2),'平均',round(sum(w0)/25,3),'→',round(x[4],3),x[1],'候選',len(S),flush=True)
        for q in L_:O[q]=x[2]
        pickle.dump(O,open(f'{Z}/fine_{i}{os.environ.get('TAG','')}.pkl','wb'))
