# 「パワフル」共用字串被中職樂天隊名蓋掉：難度第 5 級等處改指到正確字串
import struct
from asm import asm
B='/Volumes/威中Mac/實況野球2026/libs/模式自訂/基底/main.patched.bin.before-1227b'
BAD=0x34a2959
def patches():
  b=open(B,'rb').read();s=lambda x:b[x:b.find(b'\0',x)].decode(errors='replace') if 0x2e00000<x<0x4300000 else ''
  best=b.find('\0最強\0'.encode())+1;assert best>0
  r=[];p=struct.pack('<Q',BAD);i=-1
  while(i:=b.find(p,i+1))>=0:
    q=[s(x) for x in struct.unpack_from('<4Q',b,i-32)]
    if '超強' in q[-3:]:r.append((i,struct.pack('<Q',best)))
  z=lambda t:b.find(b'\0'+t.encode()+b'\0')+1
  for a,t in[(0x52f13c8,'最強'),(0x52f1a08,'最強'),(0x5324ce0,'威力十足的'),(0x573e308,'實況'),(0x5268798,'實況')]+[(k,'實況') for k in range(0x5ac6ff0,0x5ac7018,8)]:
    if b[a:a+8]==p:r.append((a,struct.pack('<Q',z(t))))
  d=(best>>12)-(0x7890e4>>12)
  w=struct.unpack_from('<2I',b,0x7890e4);
  for a in(0x7890e0,0x7890e4,0x7890e8):
    x=struct.unpack_from('<I',b,a)[0]
    if x&0x9f000000==0x90000000:ad=a;rd=x&31
    if x&0xffc00000==0x91000000 and (x>>10&0xfff)==(BAD&0xfff):ae=a
  d=((best>>12)-(ad>>12))&0x1fffff
  y=struct.unpack_from('<I',b,ae)[0]
  r+=[(ad,struct.pack('<I',0x90000000|((d&3)<<29)|((d>>2)<<5)|rd)),(ae,struct.pack('<I',(y&~0x3ffc00)|((best&0xfff)<<10)))]
  return r
if __name__=='__main__':
  for a,c in patches():print(hex(a),c.hex())
