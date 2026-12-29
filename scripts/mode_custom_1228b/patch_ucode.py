def patches():
  from asm import asm
  return [(0x151be20,asm(0x151be20,'lsr w8,w8,#2'))]  # 289～292 是國民、運動家、洛磯、白襪，不是日本代表，不跳「變更球衣」訊息
