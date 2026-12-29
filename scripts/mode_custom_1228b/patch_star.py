# 生涯「變更參賽隊伍」與「憧憬現役選手篇」：開放「其他」分頁（中職、大聯盟，隊號 245～261）並可挑其球員
import struct
from asm import asm
F='/Volumes/威中Mac/實況野球2026/libs/模式自訂/基底/main.patched.bin.before-1227b'
def patches():
  b=open(F,'rb').read();r=[];cave=[]
  g=lambda a:struct.unpack_from('<I',b,a)[0]
  for a in range(0x151e898,0x151eb40,4):
    x,y,z=g(a),g(a+4),g(a+8)
    if x&0xfffffc00==0x5103d400 and y&0xfffffc1f==0x7100401f:
      assert z&0xff00001f==0x54000008,hex(z)
      end=a+8+((z>>5)&0x7ffff)*4;st=a-8          # add xN / ldr / sub / cmp / b.hi / mov / strb / mov / str
      assert g(st)&0xffe00000 in(0x8b000000,0x8b200000,0x8b2b0000&0xffe00000),(hex(st),hex(g(st)))
      r.append((st,asm(st,'b %#x'%end)));cave.append((st+4,end))
  assert len(cave)==12,len(cave)
  F0=b.find(b'SEN_JPN.CHK\0');pg=lambda x,pc:'#%#x'%((x&~0xfff)-(pc&~0xfff))
  c1,e1=cave[0];c3,e3=cave[2];c2,e2=cave[1]
  s1=asm(c1,'sub w8,w0,#0xf5;cmp w8,#0x10;b.hi %#x;b 0xc35180'%c3);s3=asm(c3,'sub w8,w0,#0x121;cmp w8,#5;b.hi %#x;b 0xc36310;b 0x3ef168'%(c3+16))
  s2=asm(c2,'adrp x8,%s;add x8,x8,#0xf1c;str x8,[x19,#0xd8];adrp x8,%s;add x8,x8,#%#x;str x8,[x19,#0xe0];b 0x3ef180'%(pg(0x36e6f1c,c2),pg(F0,c2+12),F0&0xfff))
  assert c1+len(s1)<=e1 and c2+len(s2)<=e2 and c3+len(s3)<=e3
  r+=[(c1,s1),(c2,s2),(c3,s3),(0x1514118,asm(0x1514118,'b 0x1514168'))]   # 最後一項：「職棒球團」分頁直接列出 274～288（其餘大聯盟）
  r+=[(0x1c8167c,asm(0x1c8167c,'b 0x1c816cc')),(0x2704b60,asm(0x2704b60,'b 0x2704bb0'))]   # 季賽、大賽的同一個鎖
  # 國家隊（31～53）：名單在 SEN_WBC.CHK，另走 0xc38370
  r.append((0x3ef168,asm(0x3ef168,'sub w8,w0,#0x1f;cmp w8,#0x16;b.hi 0x3ef178;b 0xc38370;b 0xc34090')))
  r.append((0x3ef180,asm(0x3ef180,'adrp x8,%s;add x8,x8,#0x866;str x8,[x19,#0xe8];mov w8,#5;b 0x150597c'%pg(0x350b866,0x3ef180))))
  r.append((0x1528d80,asm(0x1528d80,'b 0x1529068')))   # 有球員可選
  r.append((0x1529344,asm(0x1529344,'b 0x1528d78')))
  r.append((0x150c4bc,asm(0x150c4bc,'nop')))           # 任何隊號都走通用名單
  r.append((0x150c4e0,asm(0x150c4e0,'bl %#x'%c1)))
  r.append((0x150573c,asm(0x150573c,'b %#x'%c2)))      # 多載入 SEN_SCS.CHK
  r.append((0x150d29c,asm(0x150d29c,'b 0x150d334')))   # 不限現役日職選手
  return r
if __name__=='__main__':
  for a,c in patches():print(hex(a),c.hex())
