# 找執行中攝影機：任何鏡頭檔任何一格的 (y,z,tx,ty,tz 其二) 出現在「檔案資料以外」的位址
import mem,numpy as np,pickle,time,sys,subprocess
B=pickle.load(open('cz/B.pkl','rb'));Q=[];N=[]
for i,(k,F) in enumerate(B.items()):
    if len(F)>20:Q.append(np.ascontiguousarray(F[:,1:3],'<f4').view('<u8').ravel());N.append(np.stack([np.full(len(F),i),np.arange(len(F))],1))
Q=np.concatenate(Q);N=np.concatenate(N);o=np.argsort(Q);Q=Q[o];N=N[o];K=list(B)
b=mem.b();R=[(a,z) for a,z,p in mem.regs() if 0x4000<=z<=0x20000000 and p&2 and a>=0x7000000000]
R=[(b+0x5a00000,0x5940000)]+R;T=float(sys.argv[1]);t0=time.time();C={};r=0
while time.time()-t0<T:
    r+=1
    for a,z in R:
        if time.time()-t0>T:break
        for q in range(0,z,1<<24):
            try:d=np.frombuffer(mem.rd(a+q,min(1<<24,z-q)//4*4),'<u4')
            except Exception:continue
            if len(d)<20 or not d.any():continue
            v=d[:-1].astype('<u8')|(d[1:].astype('<u8')<<np.uint64(32));x=np.searchsorted(Q,v);x[x==len(Q)]=0;w=np.flatnonzero((Q[x]==v)&(d[:-1]!=0)&(d[1:]!=0))
            for e in w:
                if e<1 or e+9>=len(d):continue
                k,j=N[x[e]];F=B[K[k]];f=d[e-1:e+8].view('<f4')
                if abs(abs(f[0])-abs(F[j,0]))>.01:continue
                if j+1<len(F) and e+8<len(d) and d[e+7:e+8].view('<f4')[0]==F[j+1,1]:continue   # 檔案本身
                if j>0 and e>=7 and d[e-7:e-6].view('<f4')[0]==F[j-1,1]:continue
                ad=a+q+int(e-1)*4;C.setdefault(ad,set()).add((K[k],int(j)))
    print(round(time.time()-t0),[(hex(a),len(v),sorted(v)[0]) for a,v in C.items()][:14],flush=True)
L=sorted(C.items(),key=lambda c:-len(c[1]))[:25]
for a,s in L:print(hex(a),hex(a-b) if a-b<0x12000000 else '',len(s),sorted(s)[:4])
pickle.dump([a for a,_ in L],open('cz/live.pkl','wb'))
