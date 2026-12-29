import numpy as np,sys
P='/Volumes/威中Mac/實況野球2026/模式測試/mac/main.patched.bin'
f=np.fromfile(P,'<u4',count=0x2e84000//4)
for a in sys.argv[1:]:
  v=int(a,16);z=np.nonzero(((f&0x7fe00000)==0x52800000)&(((f>>5)&0xffff)==v))[0]*4
  print(a,[hex(x) for x in z][:20])
