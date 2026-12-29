import mem,time,subprocess,sys,cv2,pickle,numpy as np
T=float(sys.argv[1]);n=int(sys.argv[2]);t0=time.time();i=0;RG=[(0x7127a00000,0x200000),(0x7128880000,0x40000)]
def shot(x):subprocess.run(['./s.sh',x,'480'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);return cv2.imread(x+'.jpg')
def plate(a):b=a[238:262,170:310].reshape(-1,3).astype(int).mean(0);c=a[18:24,14:60].reshape(-1,3).astype(int).mean(0);return b[0]>105 and b[0]-b[2]>45 and not(c[0]>150 and c[0]-c[2]>60)
dump=lambda:[mem.rd(a,z) for a,z in RG]
while time.time()-t0<T:
    a=shot('w0')
    if a is None or a[238:262,170:310].size==0:continue
    c=a[12:60,14:100].reshape(-1,3).astype(int).mean(0)
    hud=c[0]>150 and c[0]-c[2]>50
    if not hud and plate(a):
        f=[a];D=[dump()]
        for j in range(5):f.append(shot(f'dv_{n:02d}_{j}'));D.append(dump())
        pickle.dump((RG,D),open(f'cz/dv_{n:02d}.pkl','wb'));cv2.imwrite(f'iv_{n:02d}.jpg',np.hstack([cv2.resize(x,(380,223)) for x in f if x is not None]));print(n,round(time.time()-t0),flush=True);n+=1
    else:subprocess.run(['./k.sh',['B','B','A'][i%3],'w250'],stdout=subprocess.DEVNULL);i+=1
