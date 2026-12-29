import sys,re
from capstone import *
from collections import Counter,defaultdict
b=open('/Volumes/威中Mac/實況野球2026/模式測試/mac/main.patched.bin','rb').read()
import struct
md=Cs(CS_ARCH_ARM64,CS_MODE_ARM);md.skipdata=True
E=0x2e83740;ws=struct.unpack('<%dI'%(E//4),b[:E])
S=[i for i in range(E//4) if ws[i]&0x7fe00000==0x72a00000 and (ws[i]>>5&0xffff)==0xef]
def dis(i,j):return [(x.address,x.mnemonic,x.op_str) for x in md.disasm(b[i*4:j*4],i*4)]
fw=Counter();bw=Counter();ex=defaultdict(list)
def norm(m,o):return m+' '+re.sub(r'\b[wx](\d+|zr)\b',lambda k:k[0][0],re.sub(r'#0x[0-9a-f]{5,}','L',o))
for i in S:
  f=dis(i+1,i+22);g=dis(i-14,i)
  k=[norm(m,o) for a,m,o in f if m in('cmp','cmn','ccmp','tst','bics') and '#' in o or m.startswith('bic')]
  c=[norm(m,o) for a,m,o in g if m in('cmp','cmn','ccmp','tst','sub') and '#' in o]
  kk=' | '.join(k[:2]);fw[kk]+=1;ex[kk].append(hex(i*4));cc=' | '.join(c[-2:]);bw[cc]+=1;ex[cc].append(hex(i*4))
print(len(S),len(fw),len(bw))
for k,v in fw.most_common(25):print(v,'後:',k,ex[k][:2])
for k,v in bw.most_common(30):print(v,'前:',k,ex[k][:2])
