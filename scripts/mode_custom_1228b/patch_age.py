from asm import asm
# OB 平移函式 0x20ab180：參考年欄＝2026 的球員（大聯盟，借用 OB 格子）直接用真實出生年，兩個開局選項都一樣；年資用球員檔裡的值（farm.py 依官方初登場年寫入）
C=0x3ef148
def patches():
  t='ldur w9,[x24,#0x43];ubfx w11,w9,#18,#8;cmp w11,#126;b.ne %#x;ldr w11,[x20,#0x128];b 0x3f10e0;b 0x20ab35c'%(C+20)
  D=0x3f10e0
  return [(0x20ab354,asm(0x20ab354,'b %#x'%C)),(C,asm(C,t)),(D,asm(D,'add w11,w11,#0x76c;ldr w8,[x20,#0x124];ands w8,w8,#0x7f;csinc w8,w8,wzr,ne;b 0x20ab478'))]
