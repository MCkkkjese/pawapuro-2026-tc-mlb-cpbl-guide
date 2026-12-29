# 依指令順序，追常數暫存器與 rodata 載入，印出每個寫入
import xa,sys
w=xa.w;b=open(xa.B,'rb').read(0x5a00000)
def go(lo,hi):
  R={};Q={};o=[]
  for k in range(lo//4,hi//4):
    x=int(w[k]);op=x&0xff800000;rd=x&31;rn=x>>5&31
    if op in(0x52800000,0xd2800000):R[rd]=(x>>5&0xffff)<<16*(x>>21&3)
    elif op in(0x72800000,0xf2800000):
      h=16*(x>>21&3);R[rd]=R.get(rd,0)&~(0xffff<<h)|(x>>5&0xffff)<<h
    elif x&0x9f000000==0x90000000:
      v=((x>>5&0x7ffff)<<2|(x>>29&3));v-=(v>>20&1)<<21;R[rd]=((k*4>>12)+v)<<12
    elif x&0xffc00000==0x91000000 and rn in R:R[rd]=R[rn]+(x>>10&0xfff)
    elif x&0xffc00000 in(0x3dc00000,0xfd400000,0xf9400000,0xb9400000):
      sz={0x3dc00000:16,0xfd400000:8,0xf9400000:8,0xb9400000:4}[x&0xffc00000];a=R.get(rn)
      d=None
      if a and 0x2ec0000<a<0x5a00000:a+=(x>>10&0xfff)*sz;d=b[a:a+sz]
      if sz==16 or x&0xffc00000==0xfd400000:Q[rd]=d
      else:
        if d:R[rd]=int.from_bytes(d,'little')
        else:R.pop(rd,None)
    else:
      s=None
      for m,v,sz,q in((0xffc00000,0x39000000,1,0),(0xffc00000,0x79000000,2,0),(0xffc00000,0xb9000000,4,0),(0xffc00000,0xf9000000,8,0),(0xffc00000,0x3d800000,16,1),(0xffc00000,0xfd000000,8,1),
        (0xffe00c00,0x38000000,1,0),(0xffe00c00,0x78000000,2,0),(0xffe00c00,0xb8000000,4,0),(0xffe00c00,0xf8000000,8,0),(0xffe00c00,0x3c800000,16,1),(0xffe00c00,0xfc000000,8,1),
        (0xffe00c00,0x38200800,1,0),(0xffe00c00,0x78200800,2,0),(0xffe00c00,0xb8200800,4,0),(0xffe00c00,0xf8200800,8,0),(0xffe00c00,0x3ca00800,16,1)):
        if x&m==v:
          s=Q.get(rd) if q else (bytes(sz) if rd==31 else R[rd].to_bytes(8,'little')[:sz] if rd in R else None);break
      if s:o.append((k*4,s))
  t=b''.join(s for a,s in o);return t
for a in sys.argv[1:]:
  l,h=[int(v,16) for v in a.split('-')];print(a,go(l,h).decode('utf8','replace').replace('\0','·'))
