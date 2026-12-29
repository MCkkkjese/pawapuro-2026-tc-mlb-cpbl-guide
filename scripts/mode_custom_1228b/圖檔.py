"""讀寫 RES10 裡的圖檔：讀出解壓、寫進空位（不碰檔尾、不碰開頭）、備份 RDI、回讀核對"""
import sys,os
B='/Volumes/威中Mac/實況野球2026'
sys.path[:0]=[B+'/TheShow球場',B+'/libs']
import 空位 as K,struct,zlib,numpy as np,cv2,etcpak,txlib,shutil,json
from 空位 import rdblib,crypt
def rd(r,e):
  k=rdblib.RDI_KEY^rdblib.generate_key(e[0])
  with open(r,'rb') as f:
    q=(e[1]-rdblib.RES10_SECTOR_BASE)*512;f.seek(q);h=bytes(crypt(f.read(32),k));c=struct.unpack_from('<I',h,24)[0]
    f.seek(q);t=32+(c if e[3]==32 else e[2]);t+=-t%4;s=bytes(crypt(f.read(t),k))
  return zlib.decompress(s[32:32+c]) if e[3]==32 else s[32:32+e[2]]
def read(D,n):
  K.D=D;E=K.rdi(D+'/RES00.RDI')[2];return rd(D+'/RES10.RDB',next(e for e in E if e[0]==n))
def write(D,n,b,tag,apply):
  p,r=D+'/RES00.RDI',D+'/RES10.RDB';K.D=D;d,eo,E=K.rdi(p);d=bytearray(d);i=next(i for i,e in enumerate(E) if e[0]==n);k=rdblib.RDI_KEY^rdblib.generate_key(n);b=bytes(b)
  z=zlib.compress(b,6);size=os.path.getsize(r)
  with open(r,'rb') as f:S=K.segs(E,f)
  assert all(s[3] for s in S);j=json.load(open(B+'/libs/stamp_slot.json'));q=j['sector'];q=(q-rdblib.RES10_SECTOR_BASE if q>=rdblib.RES10_SECTOR_BASE else q)*512;S.append((q,q+j['size'],'stamp',True,0,0));S.sort()
  s=bytearray(32);s[:len(n)]=n.encode();struct.pack_into('<II',s,24,len(z),0);s+=z;s+=b'\0'*(-len(s)%4);L=-(-len(s)//512)*512
  H=[(-(-x//512)*512,y) for x,y in K.holes(S,size)];h=min((h for h in H if h[1]-h[0]>=L and h[0]>=1<<20),key=lambda h:h[1]-h[0]);cur=h[0];print(n,'原',E[i],'新位置',cur,'長',L,'空位',h)
  if not apply:return
  struct.pack_into('<I',s,28,cur//512);enc=bytes(crypt(bytes(s),k));enc+=b'\0'*(L-len(enc));struct.pack_into('<IIB',d,eo+9*i,rdblib.RES10_SECTOR_BASE+cur//512,(len(b)+3)&~3,32)
  bk=p+'.bak_before_'+tag
  if not os.path.exists(bk):shutil.copy2(p,bk)
  with open(r,'r+b') as w:w.seek(cur);w.write(enc);w.flush();os.fsync(w.fileno())
  open(p+'.tmp','wb').write(bytes(crypt(bytes(d),rdblib.RDI_KEY)));os.replace(p+'.tmp',p)
  E2=K.rdi(p)[2];assert [x for x in E2 if x[0]!=n]==[x for x in E if x[0]!=n];assert rd(r,E2[i])==b;assert os.path.getsize(r)==size and K.shift(r)==9;print('已寫入、回讀一致')
