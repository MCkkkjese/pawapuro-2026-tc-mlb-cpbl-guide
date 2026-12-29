# 反組譯＋標註：adrp 位址、浮點常數、字串
import sys,struct
from capstone import *
b=open('/Volumes/威中Mac/本地switch/games/2026-2027/image/mac/main.patched.bin','rb').read();md=Cs(CS_ARCH_ARM64,CS_MODE_LITTLE_ENDIAN)
a,e=int(sys.argv[1],16),int(sys.argv[2],16);R={}
def fl(t):
    try:
        v=struct.unpack_from('<4f',b,t);return ' '.join('%.5g'%x if 1e-5<abs(x)<1e7 or x==0 else '?' for x in v)
    except Exception:return ''
p=a
while p<e:
    n=0
    for i in md.disasm(b[p:e],p):
        n=1;p=i.address+4;c='';o=i.op_str
        try:
            if i.mnemonic=='adrp':r,v=o.split(', #');R[r]=int(v,16)
            elif i.mnemonic=='add' and o.count(',')==2 and '#' in o and 'lsl' not in o:
                d,s,v=o.split(', ');
                if s in R:
                    t=R[s]+int(v[1:],16);R[d]=t;s_=b[t:t+40].split(b'\0')[0];c=hex(t)+(' "'+s_.decode('latin1')+'"' if len(s_)>3 and all(31<x<127 for x in s_) else ' ['+fl(t)+']')
            elif i.mnemonic.startswith('ldr') and '[' in o:
                d,m=o.split(', [');m=m.rstrip(']').split(', #')
                if m[0] in R:t=R[m[0]]+(int(m[1],16) if len(m)>1 else 0);c=hex(t)+' ['+fl(t)+']' if d[0] in 'sdq' else hex(t)
            elif i.mnemonic=='mov' and o.startswith('w') and '#0x' in o:R['_'+o.split(',')[0]]=int(o.split('#')[1],16)
            elif i.mnemonic=='movk' and 'lsl #16' in o:
                w=o.split(',')[0];v=R.get('_'+w,0)|int(o.split('#')[1].split(',')[0],16)<<16;c='=%.6g'%struct.unpack('<f',struct.pack('<I',v&0xffffffff))[0]
            elif i.mnemonic=='mov' and False:pass
        except Exception:pass
        if i.mnemonic=='mov' and o.startswith('w') and '#0x' in o:
            v=int(o.split('#')[1],16)
            if v>0x30000000:c='=%.6g'%struct.unpack('<f',struct.pack('<I',v))[0]
        print('%x %s %s'%(i.address,i.mnemonic,o)+(' ; '+c if c else ''))
    if not n or p<e:print('%x .word'%p);p+=4
