"""python put.py <cdvdroot> <來源資料夾> <檔名正則> [apply]：把改好的 CHK 寫進 RES10 空位（檔案不變大、備份 RDI、回讀驗證）。新檔名自動加入索引。"""
import sys,os,re,struct,json,zlib,shutil
B='/Volumes/威中Mac/實況野球2026';sys.path[:0]=[B+'/TheShow球場']
import 空位 as K;from 空位 import rdblib,crypt
from concurrent.futures import ThreadPoolExecutor
def extend(d,new):   # 同 空位.extend，但可重複加（名稱區尾端以最大位置為準）
  f3,fc=struct.unpack_from('<II',d,12);t2=struct.unpack_from('<I',d,36)[0];o=48+(16 if f3==2 else 8);no=struct.unpack_from(f'<{fc}I',d,o);e=o+4*fc;nb=e+9*fc
  T=bytes(d[nb:nb+8*t2]);pool=bytes(d[nb+8*t2:]);g=lambda x:pool[x:pool.index(b'\0',x)].decode();end=max(x+len(g(x))+1 for x in no);assert not any(pool[end:]);pool=pool[:end]
  A=[(g(x),x,bytes(d[e+9*i:e+9*i+9])) for i,x in enumerate(no)]
  for n in new:A.append((n,len(pool),struct.pack('<IIB',0,0,0x20)));pool+=n.encode()+b'\0'
  A.sort(key=lambda a:a[0].lower());h=bytearray(d[:o]);n_=len(A);struct.pack_into('<II',h,16,n_,n_);b=bytes(h)+struct.pack(f'<{n_}I',*[a[1] for a in A])+b''.join(a[2] for a in A)+T+pool;b=bytearray(b+b'\0'*(-len(b)%0x200));struct.pack_into('<I',b,8,len(b));return bytes(b)
D,SRC,RX=sys.argv[1:4];p,r=D+'/RES00.RDI',D+'/RES10.RDB';BASE=rdblib.RES10_SECTOR_BASE
F=sorted(x for x in os.listdir(SRC) if re.fullmatch(RX,x));d,eo,E=K.rdi(p);size=os.path.getsize(r);old=E
add=[x for x in F if x not in {e[0] for e in E}]
if add:d,eo,E=K.parse(extend(d,add));assert [e for e in E if e[0] not in add]==old;print('新檔名',len(add),'索引長度',len(d))
d=bytearray(d);ix={e[0]:i for i,e in enumerate(E)};f=open(r,'rb');S=K.segs(E,f);assert all(s[3] for s in S)
if os.environ.get('FREE'):S=[s for s in S if s[2] not in F]   # 舊位置一起當空位用（要先有整檔備份）
j=json.load(open(B+'/libs/stamp_slot.json'));q=j['sector'];q=(q-BASE if q>=BASE else q)*512;S.append((q,q+j['size'],'stamp',True,0,0));S.sort()
H=[[-(-x//512)*512,y] for x,y in K.holes(S,size)];H=[h for h in H if h[0]>=1<<20]
def pk(n):
  b=open(f'{SRC}/{n}','rb').read();z=zlib.compress(b,6);h=bytearray(32);m=n.encode()[:23];h[:len(m)]=m;struct.pack_into('<I',h,24,len(z));s=bytes(h)+z;return n,b,bytearray(s+b'\0'*(-len(s)%4))
with ThreadPoolExecutor(3) as ex:W=sorted(ex.map(pk,F),key=lambda t:-len(t[2]))
if 'apply' in sys.argv:
  bk=p+'.bak_before_put';shutil.copy2(p,bk);w=open(r,'r+b')
tot=0
for n,b,s in W:
  L=-(-len(s)//512)*512;h=min((h for h in H if h[1]-h[0]>=L),key=lambda h:h[1]-h[0],default=None);assert h,'空位不夠 '+n
  c=h[0];h[0]+=L;tot+=L;struct.pack_into('<I',s,28,c//512);struct.pack_into('<IIB',d,eo+9*ix[n],BASE+c//512,(len(b)+3)&~3,32)
  if 'apply' in sys.argv:e=bytes(crypt(bytes(s),rdblib.RDI_KEY^rdblib.generate_key(n)));w.seek(c);w.write(e+b'\0'*(L-len(e)))
print(len(W),'檔 共',tot//1000000,'MB 剩空位',sum(y-x for x,y in H)//1000000,'MB')
if 'apply' in sys.argv:
  w.flush();os.fsync(w.fileno());w.close();open(p+'.tmp','wb').write(bytes(crypt(bytes(d),rdblib.RDI_KEY)));os.replace(p+'.tmp',p)
  _,_,E2=K.rdi(p);assert [e for e in E2 if e[0] not in ix or e[0] not in F]==[e for e in E if e[0] not in F]
  f=open(r,'rb');X={e[0]:e for e in E2}
  for n,b,s in W:
    k=rdblib.RDI_KEY^rdblib.generate_key(n);a=(X[n][1]-BASE)*512;f.seek(a);c=struct.unpack_from('<I',bytes(crypt(f.read(32),k)),24)[0];t=32+c;t+=-t%4;f.seek(a);assert zlib.decompress(bytes(crypt(f.read(t),k))[32:32+c])==b,n
  assert os.path.getsize(r)==size and K.shift(r)==9;print('已寫入、回讀一致')
