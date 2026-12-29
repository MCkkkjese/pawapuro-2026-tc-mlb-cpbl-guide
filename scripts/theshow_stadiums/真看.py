"""python 真看.py i/n [全]  用實際畫面檢查過場：①空洞＝往下看的方向什麼都沒畫到 ②被擋＝人物框裡有東西比人物近
每段中間一格、左右鏡像都測；全＝連沒改過的段也測。結果 $Z/look_i.pkl {(段,球場):(空洞,被擋,原廠空洞,原廠被擋)}"""
import sys,os;H=os.path.dirname(os.path.abspath(__file__));os.chdir(H);sys.path[:0]=[H,H+'/../球場預覽',H+'/../libs'];AR__=sys.argv[1:];sys.argv=['x','無']
exec(open('切鏡護日職.py').read().split("if arg.startswith('密'):")[0].replace("arg=sys.argv[1]","arg='x'",1))
import scene as SC,rdblib,time;from 裝球場 import ST
i,n=map(int,AR__[0].split('/'));W,h_=96,54
def look(S,X,mir):
    X=X.astype(float);c=X[:3]/10*[mir,1,1];g=X[3:6]/10*[mir,1,1];fv=X[6];_,_,idb,zb=S.render(c,g,fv,W=W,H=h_,ss=1,raw=True)
    f=(g-c)/max(np.linalg.norm(g-c),1e-6);r=np.cross(f,[0,1,0]);r/=max(np.linalg.norm(r),1e-6);u=np.cross(r,f);fl=h_/2/np.tan(np.radians(fv)/2);yy,xx=np.mgrid[:h_,:W];d=f[None,None]*fl+r*(xx-W/2+.5)[...,None]+u*(h_/2-yy-.5)[...,None];e=np.degrees(np.arcsin(d[...,1]/np.linalg.norm(d,axis=2)))
    dn=e<-1.5;v=float(((idb<0)&dn).mean());D=np.linalg.norm(g-c);hh=1.8/max(D,.1)*fl;m=(np.abs(yy-h_/2)<max(hh/2,1.5))&(np.abs(xx-W/2)<max(hh/6,1.5));z=zb[m]
    return v,float(((idb[m]>=0)&(z<D*.93-.6)).mean())
if __name__=='__main__':
    J={}
    for k in B:
        for a,b in seg2(B[k]):
            if b-a<9 or (len(AR__)<2 and np.array_equal(A[k][a:b],B[k][a:b])):continue
            for fr in map(float,os.environ.get('FR','.5').split()):   # FR='.05 .5 .95'＝每段多看幾格
                j=min(b-1,int(a+(b-a)*fr))
                if not U.ok(B[k][j:j+1])[0]:continue
                J.setdefault((A[k][j].tobytes(),B[k][j].tobytes()),(k,a,b,j))
    J=sorted(J.values());print('不重複的段',len(J),flush=True)
    I=rdblib.RdiIndex();ST2={c:ST[c][0] for c in ML};L=(ML+[c for c in JP])[i::n];R={}
    for c in L:
        t=time.time()
        if c in ST2:S=SC.Scene(open(f'輸出/D{ST2[c]}.CHK','rb').read())
        else:
            try:S=SC.Scene(I.read_chk(f'D{c}.CHK')[1])
            except Exception as e:print(c,'讀不到',repr(e)[:60]);continue
        bad=0
        for q in J:
            k,a,b,j=q;v=max(look(S,B[k][j],m) for m in(1,-1));bl=max(look(S,B[k][j],m)[1] for m in(1,-1))
            v=v[0]
            if v>.03 or bl>.1:
                o=[look(S,A[k][j],m) for m in(1,-1)];R[(q,c)]=(round(v,2),round(bl,2),round(max(x[0] for x in o),2),round(max(x[1] for x in o),2));bad+=1
        print(c,'有疑慮',bad,round(time.time()-t),'秒',flush=True);pickle.dump(R,open(f'{Z}/{os.environ.get("OUT","look")}_{i}.pkl','wb'))
