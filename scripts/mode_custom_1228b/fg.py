import numpy as np
b=open('/Volumes/威中Mac/本地switch/games/2026-2027/image/mac/main.patched.bin','rb').read();w=np.frombuffer(b,'<u4',0x2e83740//4)
print('cmn#6',[hex(i*4) for i in np.flatnonzero((w&0xfffffc1f)==0x3100181f) if 0x2690000<i*4<0x2760000])
