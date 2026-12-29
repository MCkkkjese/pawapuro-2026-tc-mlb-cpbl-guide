import cc,asm
# 回傳 [(位址, 位元組)]：賽程
GEN=0x2e83740
def patches():
  code=cc.build('gen_c.c',GEN+0x60,dict(F_start=0x1f2f5ac,F_rec=0x1f334d0,F_star=0x1f31414))
  # 兩聯盟都是 6～8 隊用原廠；其他用自製。x0=obj
  REM=0x3f1100;assert GEN+0x60+len(code)<=0x2e83f00;wrap=asm.asm(REM,f'''
  stp x29,x30,[sp,#-0x20]!
  str x19,[sp,#0x10]
  mov x19,x0
  bl 0x1f36070
  mov x0,x19
  ldr x19,[sp,#0x10]
  ldp x29,x30,[sp],#0x20
  b {REM+32:#x}''')
  assert len(wrap)==32
  rem=cc.build('rem_c.c',REM+32,{});assert REM+32+len(rem)<=0x3f1310
  disp=asm.asm(GEN,f'''
  stp x29,x30,[sp,#-0x20]!
  str x0,[sp,#0x10]
  bl L0
  ldr x0,[sp,#0x10]
  ldr x0,[x0,#8]
  ldp x29,x30,[sp],#0x20
  b {REM+32:#x}
  L0:
  ldr x8,[x0,#8]
  add x8,x8,#0x69f,lsl #12
  ldrb w9,[x8,#0xe6f]; cbz w9,L1
  ldrb w9,[x8,#0xe79]; cbz w9,L1
  b 0x1f2ae80
  L1: b {GEN+0x60:#x}''')
  assert len(disp)<=0x60
  # 二軍：任何隊數。x27=obj w20=開始日；保存區在原函式
  F=0x1f2ab1c
  farm=asm.asm(F,'''
  mov w8,#0x1b74; movk w8,#0x6b,lsl #16
  ldr x9,[x27,#8]; add x8,x9,x8
  ldp w10,w9,[x8]
  and w11,w10,#0xffff
  cmp w11,w9,uxth
  csel w20,w9,w10,hi
  ldr x8,[x27,#8]
  add x8,x8,#0x69f,lsl #12
  add x8,x8,#0xe6a
  ldr x9,[x8]; stur x9,[x27,#0x1c]
  ldur x9,[x8,#0xa]; stur x9,[x27,#0x24]
  mov w19,wzr
  L1: add x8,x27,x19,lsl #3
  mov w9,wzr
  L2: add x10,x8,x9
  ldrb w10,[x10,#0x1c]
  cbz w10,L3
  add w9,w9,#1
  cmp w9,#8
  b.ne L2
  L3: add x8,x27,x19
  strb w9,[x8,#0x2c]
  cmp w9,#2
  b.lo L4
  mov w10,#120
  sub w11,w9,#1
  orr w11,w11,#1
  udiv w3,w10,w11
  cmp w9,#6
  b.lo L5
  mov w10,#0x2a
  add w11,w9,w9,lsl #1
  sub w3,w10,w11
  L5: mov x0,x27
  mov w1,w19
  mov w2,w20
  bl 0x1f34660
  L4: add w19,w19,#1
  cmp w19,#2
  b.ne L1
  b 0x1f2ac60''')
  assert len(farm)<=0x1f2ac60-F,hex(len(farm))
  return [(REM,wrap+rem),(0x1effdf0,asm.asm(0x1effdf0,f'bl {REM:#x}')),(0x2098ffc,asm.asm(0x2098ffc,f'bl {REM:#x}')),(GEN,disp),(GEN+0x60,code),(F,farm),(0x1f28978,asm.asm(0x1f28978,f'bl {GEN:#x}'))]
if __name__=='__main__':
  import mem
  b=mem.b()
  for a,c in patches():print(hex(a),len(c));mem.code(b+a,c)
