# 常駐：偵測打者名牌→立刻掃鏡頭資料區；python 快認.py 秒 起號
import mem,numpy as np,pickle,time,subprocess,sys,cv2
S=pickle.load(open('cz/sig.pkl','rb'));I=np.array([np.frombuffer(s,'<u4') for s in S]);K=list(S);o=np.argsort(I[:,0]);I0=I[o]
def scan(R):
    h={}
    for a,z in R:
        for q in range(0,z,1<<24):
            try:d=np.frombuffer(mem.rd(a+q,min(1<<24,z-q)//4*4),'<u4')
            except Exception:continue
            x=np.searchsorted(I0[:,0],d[:-2]);x[x==len(I0)]=0
            for e in np.flatnonzero((I0[x,0]==d[:-2])&(d[:-2]!=0)):
                y=x[e]
                while y<len(I0) and I0[y,0]==d[e]:
                    if I0[y,1]==d[e+1] and I0[y,2]==d[e+2]:
                        for k in S[K[o[y]]]:h.setdefault(k,[]).append(a+q+int(e)*4)
                    y+=1
    return h
allr=[(a,z) for a,z,p in mem.regs() if 0x4000<=z<=0x20000000 and p&2 and a>=0x7000000000]
t=time.time();h=scan(allr);print('全掃',round(time.time()-t,1),{k:[hex(v) for v in w][:3] for k,w in h.items()},flush=True)
A_=sorted({v for w in h.values() for v in w});own=[(a,z) for a,z in allr if any(a<=v<a+z for v in A_)];print('區',[(hex(a),hex(z)) for a,z in own],flush=True)
base=set(h);n=int(sys.argv[2]);T=float(sys.argv[1]);t0=time.time();i=0
def shot(x):subprocess.run(['./s.sh',x,'480'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);return cv2.imread(x+'.jpg')
def plate(a):b=a[238:262,170:310].reshape(-1,3).astype(int).mean(0);c=a[18:24,14:60].reshape(-1,3).astype(int).mean(0);return b[0]>105 and b[0]-b[2]>45 and not(c[0]>150 and c[0]-c[2]>60)
while time.time()-t0<T:
    a=shot('w0')
    if a is not None and plate(a):
        f=[a];t=time.time();h=scan(own);dt=time.time()-t
        for j in range(6):f.append(shot(f'in_{n:02d}_{j:02d}'))
        print(n,round(dt,1),'秒',{k:len(w) for k,w in h.items() if k not in base},flush=True);cv2.imwrite(f'iv_{n:02d}.jpg',np.hstack([cv2.resize(x,(330,194)) for x in f if x is not None]));n+=1
    else:subprocess.run(['./k.sh',['B','B','A'][i%3],'w350'],stdout=subprocess.DEVNULL);i+=1
