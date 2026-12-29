# 每個呼叫點前後
import sys,struct
from capstone import *
b=open('/Volumes/威中Mac/本地switch/games/2026-2027/image/mac/main.patched.bin','rb').read();md=Cs(CS_ARCH_ARM64,CS_MODE_LITTLE_ENDIAN)
n,m=int(sys.argv[1]),int(sys.argv[2])
for a in sys.argv[3:]:
  a=int(a,16);print(hex(a),' | '.join(i.mnemonic+' '+i.op_str for i in md.disasm(b[a-4*n:a+4*m],a-4*n)))
