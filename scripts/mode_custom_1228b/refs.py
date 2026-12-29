import sys,numpy as np
b=open("/Volumes/威中Mac/本地switch/games/2026-2027/image/mac/main.patched.bin",'rb').read();N=0x2ef0000//4
w=np.frombuffer(b,'<u4',N);pc=np.arange(N,dtype=np.int64)*4
ad=(w&0x9f000000)==0x90000000;imm=(((w>>5)&0x7ffff).astype(np.int64)<<2)|((w>>29)&3);imm=np.where(imm&(1<<20),imm-(1<<21),imm);pg=np.where(ad,(pc&~0xfff)+(imm<<12),0)
addi=(w&0xffc00000)==0x91000000;ai=((w>>10)&0xfff).astype(np.int64);rn=(w>>5)&31;rd=w&31
def adr(lo,hi,D=12):
    o=[]
    for d in range(1,D):
        k=np.flatnonzero(ad[:-d]&addi[d:]&(rd[:-d]==rn[d:]));t=pg[k]+ai[k+d];m=(t>=lo)&(t<hi);o+=[(int(pc[i+d]),int(x)) for i,x in zip(k[m],t[m])]
    ls=((w&0x3b000000)==0x39000000);sz=(w>>30).astype(np.int64)+np.where((w&0xff800000)==0x3d800000,4,0)
    for d in range(1,D):
        k=np.flatnonzero(ad[:-d]&ls[d:]&(rd[:-d]==rn[d:]));t=pg[k]+(ai[k+d]<<sz[k+d]);m=(t>=lo)&(t<hi);o+=[(int(pc[i+d]),int(x)) for i,x in zip(k[m],t[m])]
    return sorted(set(o))
def bl(a):
    m=(w&0x7c000000)==0x14000000;i=(w&0x3ffffff).astype(np.int64);i=np.where(i&(1<<25),i-(1<<26),i);return [int(x) for x in pc[m&(pc+4*i==a)]]
def cs(a):e=b.find(b'\0',a);return b[a:e]
if __name__=='__main__':
    for x in sys.argv[1:]:
        if x.startswith('bl:'):print(x,[hex(i) for i in bl(int(x[3:],16))])
        else:
            l,h=x.split('-');print(x,[(hex(a),hex(t)) for a,t in adr(int(l,16),int(h,16))])
