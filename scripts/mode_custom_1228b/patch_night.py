# 大聯盟球場夜間比賽的時鐘：18:45–20:15 → 20:00–22:00（天空才會是黑夜）；日職不變。原函式 0x2bb3b80，[x19]+0xc＝球場編號、+0x28＝1 日 0 夜
from asm import asm
IDS=[6,0xd,0xe,0xf,0x10,0x11,0x12,0x15,0x16,0x17,0x18,0x19,0x1a,0x1b,0x1c,0x1d,0x1e,0x1f,0x20,0x22,0x23,0x24,0x28,0x29,0x2a];M=sum(1<<i for i in IDS)
A=0x3f0180
def patches():
  # 0x2bb0868 讀「第幾局→幾點幾分」表（0x4b893f4）；大聯盟夜間比賽一律加 2 小時。旗標要保留，所以只用 cbz/tbz
  c=asm(A,'''ldp w10,w8,[x8]
  ldr x12,[x21]
  ldrb w13,[x12,#0x28]
  cbnz w13,L1
  ldr w12,[x12,#0xc]
  mov x13,#%d
  movk x13,#%d,lsl #16
  movk x13,#%d,lsl #32
  lsr x13,x13,x12
  tbz w13,#0,L1
  add w10,w10,#2
  L1:
  b 0x2bb086c'''%(M&0xffff,M>>16&0xffff,M>>32))
  assert A+len(c)<=0x3f01f0,len(c);return [(A,c),(0x2bb0868,asm(0x2bb0868,'b %#x'%A))]
if __name__=='__main__':print([(hex(a),len(c)) for a,c in patches()])
