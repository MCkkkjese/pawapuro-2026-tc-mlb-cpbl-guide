import mem,sea,numpy as np
S=sea.S()
for nm,base,size in(('S',S,0xef8420),):
  R=np.frombuffer(mem.rd(base,size),np.uint8)
  for dt in('<u1','<u2','<u4'):
    k=int(dt[2]);A=R[:size//k*k].view(dt)
    def tri(a,b,c):return (A[:-2]==a)&(A[1:-1]==b)&(A[2:]==c)
    x=np.nonzero(tri(0,3,0))[0]
    y=tri(1,2,0)
    z=tri(2,1,0)
    for st in range(3,64):
      q=x[(x+st<len(y))];q=q[y[q+st]]
      if len(q) and len(q)<400:
        # 另一隊 2-1、2-1 在附近
        zz=np.nonzero(z[:-st]&z[st:])[0]
        for i in q:
          n=zz[(abs(zz-i)<0x8000)]
          if len(n) and len(n)<20:print(nm,dt,'stride',st,hex(int(i)*k),[hex(int(j)*k) for j in n[:4]])
