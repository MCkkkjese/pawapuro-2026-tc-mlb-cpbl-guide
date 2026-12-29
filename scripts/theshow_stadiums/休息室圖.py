"""python 休息室圖.py 球場 輸出.jpg  兩側休息室：場內看過去＋遊戲休息室鏡頭；綠柱＝遊戲放球員的位置（坐／站）"""
import sys;from 守備圖 import *;import 休息室對照 as B;from 休息室鏡頭 import D as CM
def man(p,col,h=1.25,w=.24):   # 立方體小人
    x,y,z=p;c=np.array([[a,b,d] for a in(-w,w) for b in(0,h) for d in(-w,w)])+[x,y,z];q=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)];T=[]
    for a,b,d,e in q:T+=[c[[a,b,d]],c[[a,d,e]]]
    return np.array(T)
def add(s,Ts):
    T=np.concatenate(Ts);k=s.V.reshape(len(s.mt),3,-1).shape[2];A=np.zeros((len(T),3,k),'<f4');A[...,:3]=T;n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);A[...,3:6]=(n/np.linalg.norm(n,axis=1,keepdims=True))[:,None];A[...,6:8]=.5
    im=np.full((8,8,4),255,np.uint8);im[...,:3]=(40,220,70);q=SC.mips(im);b=np.concatenate([z.reshape(-1) for z in q]).astype(np.uint8);s.keep.append(b);N=len(s.T);T2=(SC.Tex*(N+1))()
    for i in range(N):T2[i]=s.T[i]
    T2[N]=SC.Tex(b.ctypes.data,8,8,len(q));s.T=T2;m=np.array(s.mats,'<i4').copy();r=m[-1:].copy();r[:]=0;r[0,0]=N;r[0,1]=-1;s.mats=np.concatenate([m,r]);s.names=list(s.names)+['人'];s.tn=list(s.tn)+['人'];s.V=np.concatenate([s.V.reshape(len(s.mt),3,-1),A]).astype('<f4') if s.V.ndim==3 else np.concatenate([s.V.reshape(-1,3,k),A]).reshape((-1,)+s.V.shape[1:]).astype('<f4');s.mt=np.r_[s.mt,np.full(len(T),len(s.mats)-1)].astype('<i4')
if __name__=='__main__':
    n=sys.argv[1];k='N' if n=='PFONE4' else 'D';s=SC.Scene(open(f'{H}/輸出/{k}{n}.CHK','rb').read(),open(f'{H}/輸出/SPECT_{n}.CHK','rb').read());a,o,_=B.info(n,'我們');V=s.V.reshape(len(s.mt),3,-1)[...,:3];V=V[~np.isin(s.mt,[i for i,x in enumerate(s.names) if x=='觀眾'])].astype(float);P=E.pits(V);add(s,[man(p[:3]/10,0) for t in o.values() for p in t]);r=[]
    for sg,nm in((1,'一壘'),(-1,'三壘')):
        d=P[sg];c=d['c']+d['f']*(d['front']+9);t=d['c'];r.append(lab(play(s,(c[0],2.4,c[1]),(t[0],-.2,t[1]),52,hide=False),nm+'休息室（場內看）'))
        for q in('CPBENLOSE:000','CHBEN:000'):
            F=CM[q];j=len(F)//2;ph=np.radians(215);R=np.array([[np.cos(ph),0,np.sin(ph)],[0,1,0],[-np.sin(ph),0,np.cos(ph)]]);A=np.array([a[0],0,a[1]]);c,t=[(R@(F[j,i:i+3].astype(float)/10)+A)*(sg,1,1) for i in(0,3)];r.append(lab(play(s,c,t,float(F[j,6]),hide=False),nm+'　遊戲休息室鏡頭 '+q[:7]))
    cv2.imwrite(sys.argv[2],np.vstack([np.hstack(r[:3]),np.hstack(r[3:])])[...,::-1],[1,88])
