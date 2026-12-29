import sys,struct,time,zlib;sys.path[:0]=['t30','.']
import st,mem
S=st.load()[0];t=time.time();o={}
R={'頭銜國':(0x931c00,0x1200),'頭銜洋':(0x932e00,0x1200),'九人':(0x934520,0x580),'金手套':(0x934ca0,0x640),'對戰表':(0xaf575c,88),'CS列':(0x6a2fb8+2432*24,18*24)}
while time.time()-t<float(sys.argv[1]):
  X=st.load();d=struct.unpack('<H',mem.rd(S+0x69ff18,2))[0]
  for k,(a,n) in R.items():
    c=zlib.crc32(mem.rd(S+a,n))
    if o.get(k)!=c:o[k]=c;print('日',d,'頁',X[3][4],k,'變',flush=True)
  time.sleep(.15)
print('日',d)
