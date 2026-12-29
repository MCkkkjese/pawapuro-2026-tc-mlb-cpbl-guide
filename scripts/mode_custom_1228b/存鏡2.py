import mem,time,subprocess,sys,cv2,pickle,numpy as np
T=float(sys.argv[1]);n=int(sys.argv[2]);t0=time.time();i=0;b=mem.b();RG=[(0x7127a00000,0x200000),(0x7128800000,0x100000),(b+0x11200000,0x140000),(b+0xd600000,0x200000)]
def shot(x):subprocess.run(['./s.sh',x,'480'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);return cv2.imread(x+'.jpg')
def plate(a):b=a[244:262,150:210].reshape(-1,3).astype(int).mean(0);c=a[18:24,14:60].reshape(-1,3).astype(int).mean(0);e=a[236:262,340:470].reshape(-1,3).astype(int).mean(0);return b[0]>100 and b[0]-b[2]>40 and not(c[0]>150 and c[0]-c[2]>60) and not(a[195:255,400:450].reshape(-1,3).astype(int).mean(0)[0]>150)
def dump():
    o=[]
    for a,z in RG:
        try:o.append(mem.rd(a,z))
        except Exception:o.append(b'')
    return o
while time.time()-t0<T:
    d=dump();a=shot('w0')
    if a is None or a.shape[0]<270:continue
    if plate(a):
        d2=dump();pickle.dump((RG,d,d2),open(f'cz/dw_{n:02d}.pkl','wb'));cv2.imwrite(f'dw_{n:02d}.jpg',a);print(n,round(time.time()-t0,1),flush=True);n+=1;time.sleep(.25)
    else:subprocess.run(['./k.sh',['B','B','A'][i%3],'w250'],stdout=subprocess.DEVNULL);i+=1
