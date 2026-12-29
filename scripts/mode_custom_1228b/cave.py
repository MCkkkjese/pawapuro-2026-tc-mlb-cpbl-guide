import xa,numpy as np
w=np.asarray(xa.w);raw=xa.raw;st=xa.st.astype(np.int64);n=len(w)
i=np.arange(n);en=np.append(st[1:],n);sz=(en-st)*4
f=lambda t:np.searchsorted(st,t,'right')-1
kinds={}
cur=None
def mark(src,t):
  ok=(t>=0)&(t<n);s=f(src[ok]);d=f(t[ok]);np.add.at(cur,d[s!=d],1)
def new(k):
  global cur;cur=np.zeros(len(st),int);kinds[k]=cur
def br(m,bits,sh):
  s=i[m];o=((w[m]>>sh)&((1<<bits)-1)).astype(np.int64);o=np.where(o>>(bits-1),o-(1<<bits),o);mark(s,s+o)
new('b');br((w&0x7c000000)==0x14000000,26,0)
new('bc');br((w&0xff000010)==0x54000000,19,5);br((w&0x7e000000)==0x34000000,19,5);br((w&0x7e000000)==0x36000000,14,5)
new('ptr');z=raw[(raw<n*4)&(raw%4==0)&(raw>=0x400)];np.add.at(cur,f(z.astype(np.int64)//4),1)
new('adrp');m=np.flatnonzero((w&0x9f000000)==0x90000000);v=w[m];im=(((v>>5)&0x7ffff)<<2|((v>>29)&3)).astype(np.int64);im=np.where(im>>20,im-(1<<21),im);pg=(m//1024+im)*4096;rd=v&31
for k in range(1,24):
  j=m+k;ok=j<n;a=w[np.minimum(j,n-1)];h=ok&((a&0xffc00000)==0x91000000)&(((a>>5)&31)==rd)
  t=pg[h]+((a[h]>>10)&0xfff).astype(np.int64);u=(t<n*4)&(t>=0);t=t[u]//4;s=m[h][u];np.add.at(cur,f(t),f(s)!=f(t))
new('adr');m=np.flatnonzero((w&0x9f000000)==0x10000000);v=w[m];im=(((v>>5)&0x7ffff)<<2|((v>>29)&3)).astype(np.int64);im=np.where(im>>20,im-(1<<21),im);mark(m,(m*4+im)//4)
