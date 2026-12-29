# 找立即數：cmp / mov
import sys;from refs import *
A=sys.argv[1:];sys.argv=['x']
for a in A:
    v=int(a,0)
    c=((w&0x7f800000)==0x71000000)&(((w>>10)&0xfff)==v)&((w&31)==31)
    m=((w&0x7fe00000)==0x52800000)&(((w>>5)&0xffff)==v)
    from collections import Counter
    f=lambda k:Counter((int(x)>>12) for x in pc[k])
    print(a,'cmp',int(c.sum()),[(hex(p<<12),n) for p,n in sorted(f(c).items())][:60]);print('   mov',int(m.sum()),[(hex(p<<12),n) for p,n in sorted(f(m).items())][:60])
