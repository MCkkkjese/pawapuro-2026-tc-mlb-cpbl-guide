import sys
from capstone import *
b=open("/Volumes/威中Mac/實況野球2026/模式測試/mac/main.patched.bin","rb").read();md=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
for x in sys.argv[1:]:
  a=int(x,16);print('==',x)
  for y in md.disasm(b[a-20:a+44],a-20):print(f'{"*" if y.address==a else " "}{y.address:x} {y.mnemonic} {y.op_str}')
