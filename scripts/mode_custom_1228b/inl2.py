# 掃出編譯器直接寫成指令的字串（逐 byte / 逐 word 寫入堆疊）
import xa,numpy as np,re
w=xa.w[:0x2ec0000//4]
# 種子：mov w,#0xe3 或任何 movz/movk 含 0x81e3/0x82e3/0x83e3
mz=((w&0xff800000)==0x52800000)|((w&0xff800000)==0x72800000)|((w&0xff800000)==0xd2800000)|((w&0xff800000)==0xf2800000)
im=(w>>5)&0xffff
s=np.nonzero(mz&((im==0xe3)|np.isin(im,[0x81e3,0x82e3,0x83e3])|(np.isin(im>>8,[0xe3])&np.isin(im&255,range(0x80,0xc0)))))[0]
B=[]
for i in s:
  if B and i-B[-1][1]<60:B[-1][1]=int(i)
  else:B.append([int(i),int(i)])

def run(lo,hi):
  R={};O={};M={}
  for k in range(lo,hi):
    x=int(w[k]);op=x&0xff800000;rd=x&31;rn=x>>5&31
    if op in(0x52800000,0xd2800000):R[rd]=(x>>5&0xffff)<<16*(x>>21&3);O.pop(rd,None)
    elif op in(0x72800000,0xf2800000) and rd in R:h=16*(x>>21&3);R[rd]=R[rd]&~(0xffff<<h)|(x>>5&0xffff)<<h
    elif x&0xffc00000 in(0x51000000,0x11000000):n=x>>10&0xfff;n=-n if x&0x40000000 else n;b,o=O.get(rn,((rn,'r'),0));O[rd]=(b,o+n);R.pop(rd,None)
    elif x&0xffe0fc00==0x38204800:  # strb w,[x,w,uxtw]
      m=x>>16&31;b,o=O.get(m,((m,'r'),0))
      v=0 if rd==31 else R.get(rd)
      if v is not None:M.setdefault((rn,b),{})[o]=v&255
    else:
      for q,sz in((0x39000000,1),(0x79000000,2),(0xb9000000,4),(0xf9000000,8)):
        if x&0xffc00000==q:
          v=0 if rd==31 else R.get(rd);o=(x>>10&0xfff)*sz
          if v is not None:
            for t in range(sz):M.setdefault((rn,'i'),{})[o+t]=v>>8*t&255
          break
      else:
        for q,sz in((0x38000000,1),(0x78000000,2),(0xb8000000,4),(0xf8000000,8)):
          if x&0xffe00c00==q:
            v=0 if rd==31 else R.get(rd);o=x>>12&0x1ff;o-=512 if o>255 else 0
            if v is not None:
              for t in range(sz):M.setdefault((rn,'i'),{})[o+t]=v>>8*t&255
            break
        else:
          if op not in(0x14000000,):
            if x&0x1f!=31 and x&0x3b000000==0x39000000 and x&0xc00000:R.pop(rd,None)
  o=[]
  for k_,d in M.items():
    r=bytes(d.get(i,0) for i in range(min(d),max(d)+1)) if max(d)-min(d)<4000 else b''
    for z in r.split(b'\0'):
      t=z.decode('utf8','ignore')
      o.append(t) if len(t.encode())>5 and re.search('[\u3041-\u30fe\u4e00-\u9fff]',t) else 0
  return o

for a,b in B:
  if 0x14c0000<a*4<0x1e70000 or 0x2030000<a*4<0x2220000 or 0x27a0000<a*4<0x27c0000 or 0x90c000<a*4<0x90e000:
    print(hex(a*4),hex(b*4),run(max(0,a-90),b+120))
