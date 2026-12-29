# 抓人.py N：連續掃描 (x,y,z,1) 座標
import mem,sys,time,subprocess,pickle,numpy as np
RS=[(a,z) for a,z,p in mem.regs() if p&2 and 0x4000<=z<=0x40000000 and a>=0x7000000000]
def scan(rs):
    A=[];V=[]
    for a,z in rs:
        for q in range(0,z,1<<24):
            try:d=np.frombuffer(mem.rd(a+q,min(1<<24,z-q)//4*4),'<f4')
            except Exception:break
            w=np.flatnonzero(d[3:]==1.0)
            if not len(w):continue
            x,y,Z=d[w],d[w+1],d[w+2]
            with np.errstate(all='ignore'):m=(np.abs(x)>60)&(np.abs(x)<420)&(np.abs(y)<25)&(Z>-300)&(Z<130)&(Z!=0)
            A.append(a+q+w[m]*4);V.append(d[w[m][:,None]+np.arange(3)])
    return np.concatenate(A),np.concatenate(V)
t0=time.time()
for n in range(int(sys.argv[1])):
    subprocess.run(['./s.sh',f'zz_{n}','480'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    t=time.time();A,V=scan(RS);pickle.dump((t-t0,A,V),open(f'cz/zz_{n}.pkl','wb'));print(n,len(A),round(t-t0,1),round(time.time()-t,1),flush=True)
