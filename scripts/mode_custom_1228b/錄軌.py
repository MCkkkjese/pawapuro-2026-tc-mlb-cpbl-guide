import mem,time,subprocess,sys,threading,numpy as np,pickle
T=float(sys.argv[1]);AD=int(sys.argv[2],16);n=sys.argv[3];L=[];S=[];go=True;t0=time.time()
def drv():
    i=j=0
    while go:
        subprocess.run(['./k.sh',['B','B','A'][i%3],'w350'],stdout=subprocess.DEVNULL);i+=1
        for _ in range(3):subprocess.run(['./s.sh',f'tr_{n}_{j:03d}','320'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);S.append((time.time()-t0,j));j+=1
threading.Thread(target=drv,daemon=True).start()
while time.time()-t0<T:L.append((time.time()-t0,mem.rd(AD,0x60)));time.sleep(.03)
go=False;time.sleep(.6)
P=np.array([np.frombuffer(b,'<f4') for _,b in L]);t=np.array([x for x,_ in L]);pickle.dump((t,P,S),open(f'cz/tr_{n}.pkl','wb'))
p=P[:,4:7];st=np.r_[0,np.flatnonzero(np.linalg.norm(np.diff(p,axis=0),axis=1)>2.5)+1,len(p)]
for a,b in zip(st,st[1:]):
    if b-a<3:continue
    q=p[a:b]
    if q[:,1].max()>25:continue
    print(round(t[a],1),'–',round(t[b-1],1),q[0].round(1).tolist(),'→',q[-1].round(1).tolist(),'轉',P[a,8:14].round(2).tolist())
