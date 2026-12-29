"""python 休息室定位.py 球場…  定位點在休息室前緣附近掃一遍，挑兩側的休息室鏡頭都看得到人的位置 → 輸出/定位_球場.json"""
import sys,json;from 休息室鏡頭 import *;import 環境 as E
KK=['CHBEN:000','CHBENOUFL:000','CHBENOUST:000','CPBENLOSE:000','CTBENOB1:000','CTBENOCTB:000','HRBENGUTS:000'];PH=[np.radians(205),np.radians(225)]   # 原廠 6 座驗證：鏡頭在場內側、人物在定位點
class Sub:pass
def near(g,p,r=32):
    c=g.V.mean(1);k=np.hypot(c[:,0]-p[0],c[:,2]-p[1])<r;s=Sub();s.V=np.ascontiguousarray(g.V[k]);s.n=g.n[k];s.cu=g.cu[k];s.cr_=g.cr[g.m[k]];return s
def go(n):
    k='N' if n=='PFONE4' else 'D';g=G(open(f'{H}/輸出/{k}{n}.CHK','rb').read(),open(f'{H}/輸出/SPECT_{n}.CHK','rb').read());V=np.concatenate([g.V[~g.cr[g.m]],g.F]).astype(float);D_=E.pits(V);a0,_,_=B.info(n,'我們');sd={sg:near(g,D_[sg]['c']) for sg in(1,-1)}
    f=lambda a,m=2:[float(np.mean([view(sd[sg],a,p,k,sg,m)[0] for k in KK for p in PH])) for sg in(1,-1)]
    old=f(a0);d=D_[1];o=[]
    for al in(-4,-2,0,2,4):
        for fr in(-1.2,-.8,-.4,0,.4,.8):a=d['c']+d['u']*al+d['f']*(d['front']+fr);q=f(a);o.append((round(max(q)+.012*abs(al)+.03*abs(fr+.4),3),al,fr,[round(x,2) for x in q],a.round(2).tolist()))
    o.sort();b=o[0];json.dump(dict(along=b[1],front=b[2],pos=b[4],old=old,new=b[3]),open(f'{H}/輸出/定位_{n}.json','w'));cr=g.V[g.cr[g.m]].mean(1);inp=[]
    for sg in(1,-1):
        e=D_[sg];x=cr[:,[0,2]]-e['c'];al,fd=x@e['u'],x@e['f'];inp.append(int(((np.abs(al)<e['half'])&(fd<e['front']+.5)&(fd>e['back'])&(cr[:,1]<1.6)).sum()))
    print(n,'現在擋',[round(x,2) for x in old],'→ 沿牆',b[1],'前緣',b[2],'擋',b[3],'｜其他',[(x[1],x[2],x[3]) for x in o[1:3]],'｜坑裡的觀眾',inp,flush=True)
if __name__=='__main__':
    for n in sys.argv[1:]:go(n)
