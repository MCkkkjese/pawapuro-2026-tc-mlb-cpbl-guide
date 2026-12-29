from asm import asm
# 大賽：參賽隊數 3～8 → 2～8（選單 7 項；賽程產生器放行 2 隊）
def patches():
  L=[(0x26f79c4,'add w2,w24,#2'),(0x26f7bf4,'add w8,w8,#2'),(0x26f7d38,'add w8,w8,#2'),(0x26f8158,'add w2,w9,#2'),(0x26f8994,'add w1,w8,#2'),(0x26f8b90,'add w1,w8,#2'),(0x26f8a74,'add w9,w20,#2'),
     (0x26f77e8,'mov w21,#76'),(0x26f780c,'mov w3,#7'),(0x26f7810,'mov w4,#7'),(0x26f778c,'orr x8,xzr,#0x700000007'),(0x26f87a4,'movk x8,#7,lsl #32'),(0x26f87b0,'mov w8,#7'),(0x26f87c0,'cmp w10,#6'),(0x26f87c4,'mov w9,#6'),(0x26f88e8,'cmp w10,#6'),
     (0x2723c34,'cmn w8,#7'),(0x2724d1c,'cmn w8,#7'),(0x2724d24,'mov w9,#1'),(0x2724d28,'mov w8,#0')]
  # 聯賽頒獎從第 3 名唱起；不足 3 隊改從第 2 名（否則抓到空隊伍閃退）
  A=0x2e83f9c;C=['ldr w8,[x8,#4]','cbnz w8,0x%x'%(A+16),'mov w8,#2','b 0x26bbf30','adrp x8,%#x'%(0xcc12000-0x2e83000),'ldr x8,[x8,#0x2f8]','ldrb w8,[x8,#2]','cmp w8,#3','cset w8,lo','b 0x26bbf30']
  L+=[(0x26bbf20,'b 0x%x'%A)]+[(A+4*i,t) for i,t in enumerate(C)]
  return [(a,asm(a,t)) for a,t in L]+[(0x316f59a,'。'.encode()+bytes(3)),(0x323c74d,'請選擇大會參賽隊伍數。可選擇2～8隊。'.encode())]
if __name__=='__main__':
  import struct;d=open('/Volumes/威中Mac/實況野球2026/libs/模式自訂/基底/main.patched.bin.before-1227b','rb').read()
  for a,c in patches():print(hex(a),len(c),d[a:a+4].hex(),c[:4].hex())
