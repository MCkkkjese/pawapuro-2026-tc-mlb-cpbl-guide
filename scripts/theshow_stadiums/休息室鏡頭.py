"""休息室專用過場鏡頭（座標相對 BENCH_POS）：掃描旋轉角，看哪個角度下鏡頭看得到目標點（沒被牆擋）"""
import sys,re,pickle;from 守備鏡頭 import *;import 休息室對照 as B
D=pickle.load(open(H+'/../球場工具v2/鏡頭檢查_1222/cams.pkl','rb'))
K=[k for k in D if re.match(r'(CHBEN|CTBENO|CHBENOU|HRBENGUTS|HRBENOONE|CPBENLOSE|HRBE)',k)]
def view(g,a,phi,k,mir=1,m=5):
    R=np.array([[np.cos(phi),0,np.sin(phi)],[0,1,0],[-np.sin(phi),0,np.cos(phi)]]);F=D[k];o=[]
    for j in np.unique(np.linspace(0,len(F)-1,m).astype(int)):
        c=R@(F[j,:3].astype(float)/10);t=R@(F[j,3:6].astype(float)/10);A=np.array([a[0],0,a[1]]);c,t=(c+A)*(mir,1,1),(t+A)*(mir,1,1);fov=float(np.clip(F[j,6],4,75));w=~g.cu|(((c-g.V[:,0])*g.n).sum(1)>0);i,z=ras(np.ascontiguousarray(g.V[w]),c,t,fov,W=64,Hh=36);d=np.linalg.norm(t-c);o.append((float((z<d*.85).mean()),float((z>=1e9).mean())))
    return np.mean(o,0)
if __name__=='__main__':
    print(len(K),K);S=[]
    for n in 'KOSHIEN KOBE TOKYO JINGU NAGOYA SEIBU OSAKA HIROSHIMA CHIBA'.split():
        a,_,_=B.info(n,'原廠');g=G(gds.raw(f'D{n}.CHK',0));P=np.arange(0,360,15);r=np.array([np.mean([view(g,a,np.radians(p),k)[0] for k in K]) for p in P]);S.append(r);q=np.argsort(r)[:5];print(n,a.round(1),'最不擋',[(int(P[i]),round(float(r[i]),2)) for i in q],flush=True)
    r=np.mean(S,0);print('平均',[(int(p),round(float(v),2)) for p,v in zip(P,r)])
