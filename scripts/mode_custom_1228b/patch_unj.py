# 0x121～0x124 不再當成日本代表（季賽／生涯的隊徽、球衣、場邊標示）；0x125、0x126 照舊
import struct
G=[(0x13c2260,0x13c2264),(0x150e1c0,0x150e1c4),(0x1b9209c,0x1b920a0),(0x1b920d0,0x1b920d4),(0x1b9eb5c,0x1b9eb68),(0x1b9ecac,0x1b9ecb8),(0x1d951d4,0x1d951d8),(0x1d95214,0x1d9522c),(0x1e0d28c,0x1e0d290),(0x279f6fc,0x279f710),(0x279f9a8,0x279f9b0),(0,0x279f9cc),(0x279eb98,0x279eb9c),(0x279ebac,0x279ebb0),(0xe9f884,0xe9f888),(0x18aba7c,0x18aba84),(0x18c13ac,0x18c13b4),(0x18c2fb8,0x18c2fbc),(0x18c3384,0x18c3388),(0x1f0a5d4,0x1f0a5d8)]
A='/Volumes/威中Mac/實況野球2026/libs/模式自訂/基底/main.patched.bin.before-1227b'
def patches():
  f=open(A,'rb');r=[]
  g=lambda a:(f.seek(a),struct.unpack('<I',f.read(4))[0])[1]
  for s,c in G:
    if s:
      x=g(s);i=(x>>10)&0xfff;assert i in(0x121,0x7c) and x>>24==0x51,hex(s);r.append((s,struct.pack('<I',x+(4<<10))))
    x=g(c)
    if x>>24==0x71:i=(x>>10)&0xfff;assert i in(5,6),hex(c);x-=4<<10
    elif x>>21==0x7a40>>5 or (x&0xffe00c00)==0x7a400800:i=(x>>16)&31;assert i in(5,6),hex(c);x-=4<<16
    else:raise SystemExit('指令不對 %#x %#x'%(c,x))
    r.append((c,struct.pack('<I',x)))
  return r
if __name__=='__main__':print(len(patches()))
