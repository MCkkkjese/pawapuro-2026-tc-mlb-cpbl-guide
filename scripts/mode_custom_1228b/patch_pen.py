from asm import asm
# 季賽：每聯盟最少 2 隊（原本 6）。occupied[i]=+0x74+i*0x10（第一聯盟）、+0xf4（第二）
MIN=2;O0=0x74+MIN*0x10;O1=0xf4+MIN*0x10
def patches():
  r=[]
  def p(a,end,t):
    c=asm(a,t);assert len(c)<=end-a,hex(a);r.append((a,c))
  p(0x1c8406c,0x1c84124,f'ldr x8,[x0,#0x50]; ldrb w9,[x0,#{O0}]; ldrb w10,[x0,#{O1}]; orr w9,w9,w10; eor w21,w9,#1; b 0x1c84124')
  p(0x1c84614,0x1c84658,f'ldrb w8,[x19,#{O0}]; ldrb w9,[x19,#{O1}]; orr w8,w8,w9; cbz w8,0x1c84a28; b 0x1c849b4')
  p(0x1c84af4,0x1c84b44,f'ldrb w8,[x19,#{O1}]; cbnz w8,0x1c84b54; b 0x1c84b44')
  p(0x1c84b54,0x1c84ba4,f'ldrb w8,[x19,#{O0}]; cbnz w8,0x1c84cd8; b 0x1c84ba4')
  p(0x1c872f4,0x1c8733c,f'ldr x8,[x19,#0x50]; ldrb w9,[x19,#{O0}]; ldrb w10,[x19,#{O1}]; orr w9,w9,w10; eor w26,w9,#1; b 0x1c87468')
  p(0x1c87b28,0x1c87b38,f'ldrb w8,[x24,#{O0}]; cbz w8,0x1c87c30; b 0x1c87b48')
  p(0x1c87f9c,0x1c88050,f'ldr x8,[x19,#0x50]; ldrb w9,[x19,#{O0}]; ldrb w10,[x19,#{O1}]; orr w9,w9,w10; eor w22,w9,#1; b 0x1c88054')
  p(0x1c880c0,0x1c88118,f'ldrb w8,[x24,#{O0}]; cbnz w8,0x1c88130; b 0x1c88118')
  p(0x1c886d8,0x1c8878c,f'ldrb w8,[x0,#{O0}]; ldrb w9,[x0,#{O1}]; orr w0,w8,w9; ret')
  p(0x1c89124,0x1c891ec,f'ldrb w9,[x19,#{O0}]; ldrb w10,[x19,#{O1}]; orr w9,w9,w10; eor w23,w9,#1; b 0x1c891ec')
  return r
