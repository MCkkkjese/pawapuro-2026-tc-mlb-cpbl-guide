import sys
from capstone import *
b=open("/Volumes/威中Mac/實況野球2026/libs/模式自訂/基底/main.patched.bin.before-1227b","rb").read()
a,e=int(sys.argv[1],16),int(sys.argv[2],16)
for i in Cs(CS_ARCH_ARM64,CS_MODE_ARM).disasm(b[a:e],a):print('%x %s %s'%(i.address,i.mnemonic,i.op_str))
