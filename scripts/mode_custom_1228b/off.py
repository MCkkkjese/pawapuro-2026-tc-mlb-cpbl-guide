# 找 add xN,xM,#hi,lsl#12 後面跟 +lo 的程式
import numpy as np,sys
P='/Volumes/威中Mac/實況野球2026/模式測試/mac/main.patched.bin'
f=np.fromfile(P,'<u4',count=0x2e84000//4)
def find(o,span=0):
  hi,lo=o>>12,o&0xfff
  a=np.nonzero(((f&0xffc00000)==0x91400000)&(((f>>10)&0xfff)==hi))[0]
  r=[]
  for i in a:
    for j in range(i+1,min(i+12,len(f))):
      w=int(f[j])
      if (w&0xffc00000)==0x91000000 and lo<=((w>>10)&0xfff)<=lo+span:r.append((int(i)*4,'add',(w>>10)&0xfff));break
      if (w&0x3b000000)==0x39000000:
        v=((w>>10)&0xfff)<<(w>>30)
        if lo<=v<=lo+span:r.append((int(i)*4,'ls',v));break
  # movz/movk
  m=np.nonzero(((f&0xffe00000)==0x72a00000)&(((f>>5)&0xffff)==(o>>16)))[0]
  for i in m:
    for j in range(max(0,i-6),i):
      w=int(f[j])
      if (w&0xffe00000)==0x52800000 and (w&31)==(int(f[i])&31) and (o&0xffff)<=((w>>5)&0xffff)<=(o&0xffff)+span:r.append((int(i)*4,'mov',(w>>5)&0xffff))
  return sorted(r)
for a in sys.argv[1:]:
  o,s=(a+':0').split(':')[:2]
  print(a,[(hex(x),k,hex(v)) for x,k,v in find(int(o,16),int(s,16))])
