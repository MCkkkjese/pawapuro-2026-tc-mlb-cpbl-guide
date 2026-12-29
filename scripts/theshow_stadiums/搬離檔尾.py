"""python 搬離檔尾.py [apply]  把（位置＋解開大小）超過 RES10 檔尾的檔搬到中段空位；DPFONE1 是原本就能開的，不動"""
import sys,time,shutil,json,subprocess,hashlib,zlib
from 空位 import *
B=rdblib.RES10_SECTOR_BASE;p,r=D+'/RES00.RDI',D+'/RES10.RDB';ap=sys.argv[1:]==['apply'];size=os.path.getsize(r)
assert not ap or subprocess.run(['pgrep','-f','s2arm-host'],capture_output=True).returncode==1,'模擬器開著'
d,eo,E=rdi();d=bytearray(d);ix={e[0]:i for i,e in enumerate(E)};f=open(r,'rb');S=segs(E,f)
j=json.load(open(H+'/../libs/stamp_slot.json'));a=(j['sector']-B)*512 if j['sector']>=B else j['sector']*512;S.append((a,a+j['size'],'stamp',True,0,0))
# 安裝前備份用到的位置也避開，保住還原
for q in (H+'/備份_1224_034121/RES00.RDI',):
    _,_,e2=rdi(q);S+=[s for s in segs([x for x in e2 if x[1]!=E[ix[x[0]]][1]],f) if s[3]]
S.sort();HO=[[-(-x//512)*512,y] for x,y in holes(S,size)]
def body(E_,g,n):
    e=E_[ix[n]];o=(e[1]-B)*512;k=rdblib.RDI_KEY^rdblib.generate_key(n);g.seek(o);c=struct.unpack_from('<I',bytes(crypt(g.read(32),k)),0x18)[0];t=32+c;t+=-t%4;g.seek(o);return bytes(crypt(g.read(t),k)),c
W=[]
for n,v,z,g in E:
    if v<B or n=='DPFONE1.CHK' or (v-B)*512+max(z,0x10000)<=size:continue
    b,c=body(E,f,n);L=-(-len(b)//512)*512;h=min((h for h in HO if h[1]-h[0]>=L),key=lambda h:h[1]-h[0]);cur=h[0];h[0]+=L
    k=rdblib.RDI_KEY^rdblib.generate_key(n);q=bytearray(b);struct.pack_into('<I',q,0x1c,cur//512);W.append((n,cur,bytes(crypt(bytes(q),k)),hashlib.md5(zlib.decompress(b[32:32+c])).hexdigest()));struct.pack_into('<I',d,eo+9*ix[n],B+cur//512);print(n,(v-B)*512,'→',cur,len(b),'離檔尾MB',round((size-cur)/1e6))
if ap:
    bk=H+'/備份_'+time.strftime('%m%d_%H%M%S');os.makedirs(bk);shutil.copy2(p,bk);print('備份',bk)
    with open(r,'r+b') as w:
        for n,o,x,_ in W:w.seek(o);w.write(x)
        w.flush();os.fsync(w.fileno())
    open(p+'.tmp','wb').write(bytes(crypt(bytes(d),rdblib.RDI_KEY)));os.replace(p+'.tmp',p)
    _,_,E2=rdi();f=open(r,'rb');mv={w[0] for w in W};assert [e for e in E if e[0] not in mv]==[e for e in E2 if e[0] not in mv]
    for n,_,_,m in W:b,c=body(E2,f,n);assert hashlib.md5(zlib.decompress(b[32:32+c])).hexdigest()==m,n
    S2=segs(E2,f);assert all(s[3] for s in S2) and os.path.getsize(r)==size;ov=[(x[2],y[2]) for x,y in zip(S2,S2[1:]) if y[0]<x[1] and y[0]!=x[0]]
    print('讀回一致；重疊',ov[:3])
