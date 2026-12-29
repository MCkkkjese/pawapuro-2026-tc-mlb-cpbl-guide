import numpy as np,struct

b=open('/Volumes/威中Mac/本地switch/games/2026-2027/image/mac/main.patched.bin','rb').read(0x2e84000)
w=np.frombuffer(b,'<u4')
# cinc Wd,Wn,ne  = csinc Wd,Wn,Wn,eq  -> 0x1a800400 | cond eq(0)<<12
ci=((w&0xffe0fc00)==0x1a800400)|((w&0xffe0f400)==0x1a800400)
ci=((w&0xffe00c00)==0x1a800400)&(((w>>16)&31)==((w>>5)&31))&(((w>>12)&15)==0)
i=np.flatnonzero(ci);out=[]

k=0
while k+6<len(i):
  j=k
  while j+1<len(i) and i[j+1]-i[j]<=5:j+=1
  if j-k>=5:
    a=int(i[j]);o=[]
    for q in range(a,a+14):
      v=int(w[q])
      if (v&0x7f80001f)==0x7100001f and (v>>10&0xfff) in(2,3,4,5,6,7,8,9,10,12,16):o.append('%x:cmp#%d'%(q*4,v>>10&0xfff))
    if o:out.append(('%x'%(int(i[k])*4),j-k+1,o))
  k=j+1
print(len(out))
for x in out:print(*x)
