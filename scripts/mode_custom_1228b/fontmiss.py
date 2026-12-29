# 名字用到但字型沒有的字
import sys,struct,re,collections
B='/Volumes/威中Mac/實況野球2026';sys.path[:0]=[B+'/TheShow球場','.']
import 空位 as K;from diffg import g,A,T,BASE
S={}
for f in('COMMON_FONT.CHK','G2D_FONT.CHK'):
  b=g(T,A,f);p=0
  while (p:=b.find(b'UNCDFONT',p))>=0:
    n,w,h=struct.unpack_from('<III',b,p+16);s=set()
    for k in range(n):
      c=struct.unpack_from('<I',b,p+32+k*12)[0]
      s.add(c)
      if c&0x80000000:s|=set(x for x in struct.unpack_from('<8I',b,p+(c&0x7fffffff)) if 0x4e00<=x<0xa000)
    S[f,w,h]=s;p+=8
print({k:len(v) for k,v in S.items()})
if __name__=='__main__':
  import farm as F
  d=g(T,A,'SEN_DRFT.CHK');N=collections.defaultdict(list)
  for i in range(7200):
    n=d[i*268+0:i*268+84].split(b'\0')[0].decode('utf8','replace');N['選秀日' if i<2400 else '選秀美' if i<4800 else '選秀中'].append(n)
  c=g(T,A,'SEN_SCS.CHK')
  for m in re.finditer(rb'(?:[\xe4-\xe9][\x80-\xbf]{2}){2,4}\0',c):N['球員'].append(m[0][:-1].decode('utf8','ignore'))
  for k,L in N.items():
    M=collections.defaultdict(set)
    for n in L:
      for ch in n:
        if ord(ch)>0x3000 and (z:=[q[1] for q,s in S.items() if ord(ch) not in s]):M[ch+str(z)].add(n)
    print(k,len(L),{a:sorted(b)[:3] for a,b in M.items()})
