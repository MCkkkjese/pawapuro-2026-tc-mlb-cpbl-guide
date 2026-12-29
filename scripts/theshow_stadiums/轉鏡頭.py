"""python 轉鏡頭.py 找 i/n  → 還會被擋的過場：繞著人物轉角度、抬高、推近，找所有大聯盟球場都看得到、日職不變差的位置
python 轉鏡頭.py 寫  → 套到 輸出/鏡頭"""
import sys,os,glob,pickle,struct,collections,numpy as np;m=sys.argv[1];ar=sys.argv[2:];sys.argv=['x'];import 上場鏡頭 as U
from 修過場鏡頭 import dolly
Z=os.environ['Z'];A,B=U.cams(False),U.cams(True);JP='HOKKAIDO TOKYO JINGU YOKOHAMA NAGOYA KOSHIEN HIROSHIMA MIYAGI SEIBU CHIBA OSAKA FUKUOKA'.split()
def turn(F,y,p,k):
    G=dolly(F,k).astype(float);t=F[:,3:6].astype(float);d=G[:,:3]-t;a=np.radians(y);c,s=np.cos(a),np.sin(a);x=d[:,0]*c+d[:,2]*s;z=-d[:,0]*s+d[:,2]*c;h=np.hypot(x,z);R=np.hypot(h,d[:,1]);e=np.arctan2(d[:,1],h);e2=np.clip(e+np.radians(p),-.3,1.2);e2=np.where(p==0,e,e2);u=h>1e-6;G[:,0]=t[:,0]+np.where(u,x/np.maximum(h,1e-6),0)*R*np.cos(e2);G[:,2]=t[:,2]+np.where(u,z/np.maximum(h,1e-6),1)*R*np.cos(e2);G[:,1]=t[:,1]+R*np.sin(e2);G[:,1]=np.maximum(G[:,1],4.);return G.astype('<f4')
def js_(F):
    j=[int(q) for q in U.frames(F,7) if U.ok(F[int(q):int(q)+1])[0]];return j or [0]
if __name__=='__main__' and m=='找':
    i,n=map(int,ar[0].split('/'));W=collections.defaultdict(float)
    for p in glob.glob(Z+'/upv_*.pkl'):
        for k,o,w in pickle.load(open(p,'rb')):W[k]=max(W[k],w)
    KS=sorted(k for k in W if W[k]>.05);seen={};L=[]
    for k in KS:
        h=B[k].tobytes()
        if h not in seen:seen[h]=k;L.append(k)
    if len(ar)>1:L=[k for k in L if k in ar[1:]]
    L=L[i::n];GE={}
    for f in glob.glob(Z+'/geo/*.npz'):z=np.load(f);GE[os.path.basename(f)[:-4]]=(z['T'],z['sk'])
    for k in L:
        N,O=B[k],A[k];js=js_(N);D=np.linalg.norm(N[js][:,:3]-N[js][:,3:6],axis=1).max()/10;D0=np.linalg.norm(O[js][:,:3]-O[js][:,3:6],axis=1).max()/10;ce=N[js][:,3:6].mean(0)/10;rad=max(D,D0)+3+np.ptp(N[js][:,3:6],axis=0).max()/10;sub={}
        for c,(T,sk) in GE.items():
            q=[]
            for mir in(1,-1):
                C=ce*(mir,1,1);lo,hi=T.min(1),T.max(1);w=((lo<C+rad)&(hi>C-rad)).all(1);q.append((np.ascontiguousarray(T[w]),np.ascontiguousarray(sk[w]),0,0))
            sub[c]=q
        hit=lambda c,F,jj:max(U.hit(sub[c][q],F[j],mir) for q,mir in enumerate((1,-1)) for j in jj)
        mlb=[c for c in GE if c not in JP];now={c:hit(c,N,js) for c in mlb};o0={c:max(hit(c,O,js),hit(c,N,js)*0) for c in JP};bad=sorted(now,key=now.get)[-6:]
        cand=[]
        for y in(0,15,-15,30,-30,50,-50,75,-75,100,-100,135,-135,180):
            for p in(0,8,18,32,50):
                for z in(1,.7,.5,.35,.25):
                    if D*z<2.2 and z<1:continue
                    G=turn(N,y,p,z);s=0
                    for c in bad[::-1]:
                        s+=sum(hit(c,G,[j]) for j in {js[0],js[len(js)//2],js[-1]})/18
                        if s>.3:break
                    cand.append((s+abs(y)/1500+p/1500+(1-z)*.02,y,p,z))
        cand.sort();best=None
        for s,y,p,z in cand[:16]:
            G=turn(N,y,p,z);h={c:hit(c,G,js) for c in mlb};j={c:hit(c,G,js)-o0[c] for c in JP};q=(np.mean([v>.1 for v in h.values()])+np.mean(list(h.values()))+3*max(0,max(j.values())-.05)+abs(y)/1500,y,p,z,max(h.values()),float(np.mean(list(h.values()))),max(j.values()),sum(v>.1 for v in h.values()))
            if best is None or q<best:best=q
        print(k,'人物',ce.round(1).tolist(),'距',round(D,1),'視角',round(float(N[js[0],6]),1),'影格',len(N),'｜現在 擋>10% 的球場',sum(v>.1 for v in now.values()),'平均',round(float(np.mean(list(now.values()))),2),'→',[round(float(x),2) for x in best[1:]],flush=True);pickle.dump(best,open(f'{Z}/turn_{k.replace(":","_")}.pkl','wb'))
