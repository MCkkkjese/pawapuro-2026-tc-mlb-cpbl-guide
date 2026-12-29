# ref2.py lo hi off... ：區間內找 [xN,#off] 或 mov #off 
import sys
from capstone import *
b=open('/Volumes/威中Mac/實況野球2026/模式測試/mac/main.patched.bin','rb').read()
lo,hi=int(sys.argv[1],16),int(sys.argv[2],16);S=['#0x%x'%int(x,16) for x in sys.argv[3:]]
md=Cs(CS_ARCH_ARM64,CS_MODE_ARM);md.skipdata=True
for i in md.disasm(b[lo:hi],lo):
  if any(i.op_str.endswith(s) or i.op_str.endswith(s+']') or (s+',') in i.op_str for s in S):print('%x %s %s'%(i.address,i.mnemonic,i.op_str))
