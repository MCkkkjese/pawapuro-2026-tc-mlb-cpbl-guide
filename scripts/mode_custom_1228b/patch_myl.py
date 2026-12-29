from asm import asm
# 生涯：每聯盟最少 2 隊（原本看第 7、8 格是否有隊 → 改看第 3、4 格）
def patches():
  r=[]
  for a,b,o in((0x1524a88,'x0',0x6f0),(0x1524a94,'x0',0x6f4),(0x1524bc0,'x0',0x710),(0x1524bcc,'x0',0x714),(0x1525308,'x19',0x6f0),(0x1525314,'x19',0x6f4),(0x152531c,'x19',0x710),(0x1525324,'x19',0x714)):
    r.append((a,asm(a,f'ldr w8,[{b},#{o}]')))
  return r
