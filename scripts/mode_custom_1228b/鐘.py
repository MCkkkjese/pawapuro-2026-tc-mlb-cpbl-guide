import mem,sys
from asm import asm
b=mem.b();A=0x3f0180
import struct
for a in range(A,A+0x30,4):
    if mem.u32(b+a)==struct.unpack('<I',asm(a,'add w10,w10,#2'))[0]:mem.code(b+a,asm(a,sys.argv[1]));print('時鐘改',sys.argv[1])
