# 季賽等畫面的大隊徽：0x121～0x124（國民、運動家、洛磯、白襪）改讀自己的隊徽檔（REKIDAI_LOGO_00～03），0x125/0x126 仍是日本代表
import struct
from asm import asm
B=0x3ef000;SA=0x3ec000   # B：以 編號-0x121 索引；SA：以隊伍編號索引（實體在 SA+0x2420）
N=[b'REKIDAI_LOGO_%02d'%i if i<4 else b'NAT_LOGO_00' for i in range(6)]
T=b''.join(x.ljust(32,b'\0') for x in [n+b'.CHK' for n in N])  # 每筆 32 B
S=dict([(0x13c4d84,'a9,8'),(0x150594c,'b8,10'),(0x1505f48,'b9,10'),(0x1567f00,'a9,8'),(0x1ca8740,'b20,9'),(0x1ca8758,'b20,9'),(0x1d0b2ac,'b8,9'),(0x1d0b644,'b9,10'),(0x1d97918,'b8,9'),(0x1d97df8,'b8,9'),(0x1e90fe0,'b9,10'),(0x1e90ff8,'b21,10'),(0x1e91bbc,'a8,9'),(0x1e91bd4,'a8,9'),(0x1e91bec,'a8,9'),(0x1e91c04,'a8,9'),(0x1e91eb8,'a8,9'),(0x1e92074,'a9,8'),(0x1e925b8,'a8,9'),(0x1ec1c5c,'a9,8')])
def adrp(pc,t,rd):d=((t>>12)-(pc>>12))&0x1fffff;return struct.pack('<I',0x90000000|((d&3)<<29)|((d>>2)<<5)|rd)
def patches():
  r=[(B,T),(SA+0x2420,T)]
  for a,s in S.items():
    d,i=map(int,s[1:].split(','));r+=[(a-4,adrp(a-4,SA if s[0]=='a' else B,d)+struct.pack('<I',0x8b000000|(i<<16)|(5<<10)|(d<<5)|d))]
  r+=[(0x1d0a588,adrp(0x1d0a588,B,28)),(0x1d0a58c,struct.pack('<I',0x91000000|(28<<5)|28)),(0x1d0a650,struct.pack('<I',0x8b000000|(10<<16)|(5<<10)|(28<<5)|1))]
  return r
if __name__=='__main__':
  for a,c in patches():print(hex(a),c.hex() if len(c)<20 else len(c))
