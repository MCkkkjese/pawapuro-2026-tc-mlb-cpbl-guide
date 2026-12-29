import numpy as np
P='/Volumes/威中Mac/實況野球2026/模式測試/mac/main.patched.bin'
f=np.fromfile(P,'<u4',count=0x2e84000//4)
# add xN,xM,#1,lsl#12 後接 add/ls 0x510~0x513
a=np.nonzero(((f&0xfffffc00)==0x91400400))[0];o=[]
for i in a:
  for j in range(i+1,min(i+10,len(f))):
    w=int(f[j])
    if (w&0x3fc00000)==0x39000000 or (w&0x3fc00000)==0x39400000:
      if (w>>30)==0 and 0x510<=((w>>10)&0xfff)<=0x513 and ((w>>5)&31)==(int(f[i])&31):o.append((hex(i*4),hex((w>>10)&0xfff),'st' if (w>>22)&3==0 else 'ld'));break
    if (w&0xffc00000)==0x91000000 and ((w>>10)&0xfff) in(0x510,0x910) and ((w>>5)&31)==(int(f[i])&31):o.append((hex(i*4),'add'));break
print(o)
