import mem,time,sys,numpy as np
RS=[(a,z) for a,z,p in mem.regs() if p&2 and 0x4000<=z<=0x40000000 and a>=0x7000000000];S={}
t0=time.time()
while time.time()-t0<float(sys.argv[1]):
    for a,z in RS:
        for q in range(0,z,1<<24):
            try:d=np.frombuffer(mem.rd(a+q,min(1<<24,z-q)//4*4),'<f4')
            except Exception:break
            m=(np.abs(d[:-3])>=150)&(np.abs(d[:-3])<178)&(d[1:-2]==0)&(d[2:-1]<=-20)&(d[2:-1]>-30)
            for w in np.flatnonzero(m):
                v=d[w:w+4]
                if v[0]==int(v[0]) and v[2]==int(v[2]) and not 200<v[3]<250:
                    k=(float(v[0]),float(v[2]),round(float(v[3]),3))
                    if k not in S:S[k]=1;print(round(time.time()-t0,1),hex(a+q+int(w)*4),k,flush=True)
print('結束')
