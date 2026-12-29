import mem,numpy as np,pickle,time
B=pickle.load(open('cz/B.pkl','rb'));b=mem.b();t=time.time();out={}
K=[k for k in B if k.startswith('PBSTCAM') and len(B[k])>100]
L=[]
for k in K:F=B[k];L.append((F[:,:3].min(0)-.6,F[:,:3].max(0)+.6,F[:,3:6].min(0)-.6,F[:,3:6].max(0)+.6,k))
def scan(base,data):
  f=np.frombuffer(data,'<f4');n=len(f)-8;r=[]
  for lo,hi,l2,h2,k in L:
    w=np.flatnonzero((f[:n]>=lo[0])&(f[:n]<=hi[0])&(f[1:n+1]>=lo[1])&(f[1:n+1]<=hi[1])&(f[2:n+2]>=lo[2])&(f[2:n+2]<=hi[2]))
    for i in w:r.append((hex(base+int(i)*4),k,f[i:i+8].round(1).tolist()))
    lm,hm=lo/10,hi/10
  return r
while time.time()-t<40:
  for o in range(0x5a00000,0x11340000,1<<22):
    try:d=mem.rd(b+o,1<<22)
    except Exception:continue
    for a,k,v in scan(o,d):
      if a not in out:out[a]=(k,v);print(round(time.time()-t,1),a,k,v,flush=True)
  if len(out)>30:break
