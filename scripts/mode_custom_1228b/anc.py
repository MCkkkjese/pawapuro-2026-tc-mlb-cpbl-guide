# anc.py ID x1 z1 x3 z3：執行中改進出點；並記錄取點的呼叫端
import mem,struct,sys
from asm import asm
b=mem.b();i=int(sys.argv[1],0);v=[float(x)*10 for x in sys.argv[2:6]]
a=b+0x3784260+24*i;print('原',struct.unpack('<6f',mem.rd(a,24)));mem.wr(a,struct.pack('<6f',v[0],0,v[1],v[2],0,v[3]));print('新',struct.unpack('<6f',mem.rd(a,24)))
def adrp(pc,t,rd):d=((t>>12)-(pc>>12))&0x1fffff;return '.word %#x'%(0x90000000|((d&3)<<29)|((d>>2)<<5)|rd)
A=0x462ed0
mem.code(b+A,asm(A,adrp(A,0x11336000,9)+'\nldr w10,[x9,#0x7f0]\nand w11,w10,#31\nadd w10,w10,#1\nstr w10,[x9,#0x7f0]\nadd x9,x9,w11,uxtw #3\nstr w30,[x9,#0x7f8]\nsub sp,sp,#0x20\nb 0x29d83b4'));mem.code(b+0x29d83b0,asm(0x29d83b0,'b %#x'%A))
