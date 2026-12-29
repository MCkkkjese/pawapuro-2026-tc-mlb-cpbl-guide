from capstone import *
import struct,re,sys
B="/Volumes/威中Mac/實況野球2026/模式測試/mac/main.patched.bin"
b=open(B,"rb").read();md=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
S=[0x8db0cc,0x8db180,0x8db4bc,0x8db640,0x8dc210,0x8dc2a0,0x8dc55c,0x8dc6a8,0xbf30e4,0xbf3384,0xbf3594,0x13c4d84,0x150594c,0x1505f48,0x1567f00,0x1ca8740,0x1ca8758,0x1d0a58c,0x1d0b2ac,0x1d0b644,0x1d97918,0x1d97df8,0x1e90fe0,0x1e90ff8,0x1e91bbc,0x1e91bd4,0x1e91bec,0x1e91c04,0x1e91eb8,0x1e92074,0x1e925b8,0x1ec1c5c,0x271b5c4,0x271b724]
for a in S:
  print('---',hex(a));print('\n'.join(f'{"*" if y.address==a else " "}{y.address:x} {y.mnemonic} {y.op_str}' for y in md.disasm(b[a-24:a+16],a-24)))
z=[o for o in range(0x210,len(b)-96,0x1000) if not any(b[o-16:o+112])]
print([hex(o) for o in z if o<0x5000000][:60])
