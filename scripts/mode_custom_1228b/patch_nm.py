# 隊名函式對 0x112（水手）寫死「讀賣」、對 0x118（皇家）寫死「東北楽天」：比較值改成永不相等，走一般隊名表
import struct
L=[0xd18178,0xbfe064,0xbfe06c,0xbfdab4,0xbfdabc,0xbfd9b0,0xbfe1a8]
A='/Volumes/威中Mac/實況野球2026/libs/模式自訂/基底/main.patched.bin.before-1227b'
def patches():
  f=open(A,'rb');r=[]
  for a in L:
    f.seek(a);x=struct.unpack('<I',f.read(4))[0];assert x>>24==0x71 and (x>>10)&0xfff in(0x112,0x118) and x&31==31,hex(a)
    r.append((a,struct.pack('<I',x|0xfff<<10)))
  return r
