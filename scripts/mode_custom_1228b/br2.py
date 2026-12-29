import sys,numpy as np
b=open('/Volumes/威中Mac/實況野球2026/模式測試/mac/main.patched.bin','rb').read();w=np.frombuffer(b,'<u4',0x2ef0000//4)
def sx(v,n):return v-(1<<n) if v>>(n-1) else v
for t in sys.argv[1:]:
  t=int(t,16);o=[]
  for i in range(max(0,t//4-300000),t//4+300000):
    x=int(w[i]);p=i*4
    if x&0xff000010==0x54000000 or x&0x7e000000==0x34000000:d=sx(x>>5&0x7ffff,19)*4
    elif x&0x7e000000==0x36000000:d=sx(x>>5&0x3fff,14)*4
    elif x&0x7c000000==0x14000000:d=sx(x&0x3ffffff,26)*4
    else:continue
    if p+d==t:o.append(hex(p))
  print(hex(t),o)
