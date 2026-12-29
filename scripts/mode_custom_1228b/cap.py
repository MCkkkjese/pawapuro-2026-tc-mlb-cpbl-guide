import numpy as np
b=open('/Volumes/威中Mac/本地switch/games/2026-2027/image/mac/main.patched.bin','rb').read();w=np.frombuffer(b,'<u4',0x2e83740//4);pc=np.arange(len(w))*4
m=(pc>=0x1880000)&(pc<0x2100000)
for n in(15,16,17,18):
  k=((w&0x7f80001f)==0x7100001f)&(((w>>10)&0xfff)==n)&m
  print('cmp #%d'%n,int(k.sum()),'處')
