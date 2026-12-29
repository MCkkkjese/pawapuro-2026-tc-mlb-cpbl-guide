from capstone import *
import array
b=open("/Volumes/威中Mac/實況野球2026/模式測試/mac/main.patched.bin","rb").read()
md=Cs(CS_ARCH_ARM64,CS_MODE_ARM);w=array.array('I',b[:0x2e84000])
s=lambda o:b[o:o+30].split(b'\0')[0].decode('utf8','replace')
print(s(0x31e0a43),s(0x3595cc2),s(0x319d4b8),s(0x359540f))
for i,x in enumerate(w):
  if x&0xffc0001f==0x7100001f and 0x112<=(x>>10)&0xfff<=0x124 and (x>>10)&0xfff not in(0x120,):
    n=list(md.disasm(b[i*4:i*4+8],i*4))
    if len(n)>1 and n[1].mnemonic in('b.eq','b.ne'):print(n[0].op_str,hex(i*4),n[1].mnemonic,n[1].op_str)
