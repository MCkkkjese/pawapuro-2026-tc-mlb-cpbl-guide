import subprocess,sys,cv2,time,numpy as np,mem,pickle
T=float(sys.argv[1]);t0=time.time();i=0;src=open('存鏡2.py').read();exec(src[src.index('def shot'):src.index('def dump')])
b=mem.b();RG=[(b+0x5a00000,0x5940000)]+[(a,z) for a,z,p in mem.regs() if 0x4000<=z<=0x20000000 and p&2 and a>=0x7000000000]
def scan(lim):
    t=time.time();out=[]
    for a,z in RG:
        for q in range(0,z,1<<24):
            if time.time()-t>lim:return out
            try:f=np.frombuffer(mem.rd(a+q,min((1<<24)+64,z-q)//4*4),'<f4')
            except Exception:continue
            if len(f)<20:continue
            s=f*f;n=s[:-18]+s[1:-17]+s[2:-16];w=np.flatnonzero(np.abs(n-1)<2e-4)
            if not len(w):continue
            w=w[(np.abs(n[np.minimum(w+4,len(n)-1)]-1)<2e-4)&(np.abs(n[np.minimum(w+8,len(n)-1)]-1)<2e-4)]
            if not len(w):continue
            M=np.stack([np.stack([f[w+4*r+c] for c in range(3)],1) for r in range(3)],1).astype(float)
            g=np.abs(np.einsum('nij,nkj->nik',M,M)-np.eye(3)).max((1,2))<2e-3;w=w[g];M=M[g]
            if not len(w):continue
            for nm,tr,R in(('列',np.stack([f[w+3],f[w+7],f[w+11]],1).astype(float),M),('行',np.stack([f[w+12],f[w+13],f[w+14]],1).astype(float),M.transpose(0,2,1))):
                p=-np.einsum('nji,nj->ni',R,tr)
                for sg,pp in(('V',p),('W',tr)):
                    h=np.hypot(pp[:,0],pp[:,2]);k=(h>9)&(h<60)&(pp[:,1]>-3)&(pp[:,1]<14)
                    for e in np.flatnonzero(k):
                        to=np.array([0,1,0])-pp[e];to/=np.linalg.norm(to);al=max(np.abs(R[e]@to).max(),np.abs(R[e].T@to).max())
                        if al>.985:out.append((hex(a+q+int(w[e])*4),nm,sg,pp[e].round(2).tolist(),round(al,3)))
    return out
run=0;n=0
while time.time()-t0<T:
    a=shot('w0')
    if a is None or a.shape[0]<270:continue
    if plate(a):
        g=a[40:230].reshape(-1,3).astype(int);green=((g[:,1]>g[:,0]+8)&(g[:,1]>g[:,2]+8)).mean()
        if green<.05:
            r=scan(9);a2=shot('w1');cv2.imwrite(f'mx_{n}.jpg',np.hstack([a,a2]));print('---',n,round(time.time()-t0),len(r),flush=True);seen=set()
            for x in r:
                k=tuple(np.round(x[3],1))
                if k not in seen:seen.add(k);print(x,flush=True)
            n+=1
        else:time.sleep(.2)
    else:subprocess.run(['./k.sh',['B','B','A'][i%3],'w250'],stdout=subprocess.DEVNULL);i+=1
