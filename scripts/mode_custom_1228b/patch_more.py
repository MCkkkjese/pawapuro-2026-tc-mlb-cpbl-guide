from asm import asm
TOP=0x2e83f00   # 名次查詢：沒有該名次就往前遞補（明星賽教練群固定取前 3 名）
CALLS=[0x1ecfabc,0x1ecfd58]+[0x2df36c0,0x2df36f8,0x2df3720,0x2df3748,0x2df3848,0x2df3880,0x2df38a8,0x2df38d0,0x2df3a4c,0x2df3a88,0x2df3ab0,0x2df3ad8,0x2df3bd4,0x2df3c10,0x2df3c38,0x2df3c60]
def patches():
  s='刪除所選球隊。（不可少於６支球隊）'.encode()
  top=asm(TOP,'''
  stp x29,x30,[sp,#-0x30]!
  mov x29,sp
  stp x19,x20,[sp,#0x10]
  str x21,[sp,#0x20]
  mov x19,x0
  mov w20,w1
  mov w21,w2
  L1: mov x0,x19
  mov w1,w20
  mov w2,w21
  bl 0x1ed078c
  tst w0,#0xff
  b.ne L2
  cbz w21,L2
  sub w21,w21,#1
  b L1
  L2: ldr x21,[sp,#0x20]
  ldp x19,x20,[sp,#0x10]
  ldp x29,x30,[sp],#0x30
  ret''')
  assert TOP+len(top)<=0x2e83f50
  # 只有 2 隊的聯盟：高潮系列賽沒有第一階段，第 1、2 名直接打決賽
  CS=0x2e83f50
  cs=asm(CS,'''
  cmp w10,#2
  b.eq L1
  ldrb w8,[x21,#3]
  b 0x1ff3b38
  L1:
  ldrb w9,[x8]
  strb w9,[x21]
  ldrb w9,[x8,#0xe]
  strb w9,[x21,#1]
  b 0x1ff3a20''')
  W=CS+len(cs)
  w=asm(W,'''
  ldrb w10,[x0]
  cbz w10,L1
  ldrb w10,[x0,#1]
  cbz w10,L1
  mov w8,wzr
  L1: mov w0,w8
  ret''')
  assert W+len(w)<=0x2e83fe0
  return [(0x3521074,s.replace('６'.encode(),'２'.encode())),(TOP,top),(CS,cs),(W,w),(0x1ff3b34,asm(0x1ff3b34,f'b {CS:#x}')),(0x1a07ba8,asm(0x1a07ba8,'cbz w15,0x1a07bf4')),(0x1a07db4,asm(0x1a07db4,'nop')),(0x1a07bf4,asm(0x1a07bf4,f'b {W:#x}'))]+[(a,asm(a,f'bl {TOP:#x}')) for a in CALLS]
