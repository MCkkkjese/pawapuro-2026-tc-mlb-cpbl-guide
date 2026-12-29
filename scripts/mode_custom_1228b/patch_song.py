# 開場曲／情境曲欄位：大聯盟一律通用(16)，中職六隊各自(17..22)，關掉編號 41 → 中華隊的入口
import struct
from asm import asm
def patches():
  A=0x2e68ce0
  c=asm(A,'''sub w8,w0,#0xf5
  mov w0,#0x10
  cmp w8,#6
  b.hs L1
  adr x9,%#x
  ldrb w0,[x9,x8]
  L1:
  b 0x2d9c324'''%(A+28))+bytes([18,19,20,17,21,22,0,0])
  assert len(c)==36 and A+36<=0x2e68d20
  return [(0x4bfa640,struct.pack('<15i',*[16]*15)),(A,c),(0x2d9c320,asm(0x2d9c320,'b %#x'%A)),(0x2e68cc8,asm(0x2e68cc8,'cmp w0,#0xfff'))]
if __name__=='__main__':print([(hex(a),c.hex()) for a,c in patches()])
