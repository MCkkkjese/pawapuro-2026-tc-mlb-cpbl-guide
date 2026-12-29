import xa,numpy as np,sys
w=np.asarray(xa.w[:0x2ec0000//4]).astype(np.int64);n=np.arange(len(w))
def rel(m,op):
  i=n[(w>>26)==op];o=w[i]&0x3ffffff;return i*4,(i+np.where(o>=1<<25,o-(1<<26),o))*4
BI,BT=rel(0,0x25);JI,JT=rel(0,5)
def head(a):
  k=a//4
  while True:
    v=int(w[k])
    if ((v&0xffc07fff)==0xa9807bfd or (v&0xffc003ff)==0xd10003ff or (v&0xffc003e0)==0xa98003e0) and int(w[k-1])&0xffffffff in(0xd65f03c0,0,0xd503201f) or ((v&0xffc003ff)==0xd10003ff or (v&0xffc07fff)==0xa9807bfd) and (int(w[k-1])>>26)==5:return k*4
    k-=1
def callers(f):return [int(x) for x in BI[BT==f]]+[-int(x) for x in JI[JT==f]]
if __name__=='__main__':
  for a in sys.argv[1:]:
    a=int(a,16);f=head(a);import struct
    v=[hex(int(i)*8) for i in (xa.raw==f).nonzero()[0]]
    print(hex(a),'fn',hex(f),[(hex(c),hex(head(abs(c)))) for c in callers(f)][:8],v[:4])
