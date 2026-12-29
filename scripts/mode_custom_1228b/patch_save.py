import struct
from asm import asm
# 系統選單與存讀檔選單的「救援」（把 SAVE 誤譯成後援成功）→「存檔」；成績用的「救援」不動
A=0x5313c00;D=(A>>12)-0x1e0d
def patches():
  return [(A,'存檔'.encode()+b'\0'),(0x1e0de18,struct.pack('<I',0x90000001|(D&3)<<29|(D>>2)<<5)+asm(0x1e0de1c,'add x1,x1,#0xc00'))]+[(a,struct.pack('<Q',A)) for a in(0x50b3ba8,0x50b3bb8,0x50b3bc8,0x50b3bd8,0x50b3bf8)]
