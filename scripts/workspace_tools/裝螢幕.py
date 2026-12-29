"""裝螢幕.py 比 k/n | 算 | 裝 — 把 暫存_螢幕/ 壓好的 50 檔寫進測試版 RES10（檔案不變大）。先「比」確認現在裝的就是我們的底稿。"""
import sys,os,struct,json,zlib,shutil,hashlib,subprocess,glob
B='/Volumes/威中Mac/實況野球2026';sys.path[:0]=[B+'/TheShow球場']
import 空位 as K;from 空位 import rdblib,crypt
D=K.D;p,r=D+'/RES00.RDI',D+'/RES10.RDB';BASE=rdblib.RES10_SECTOR_BASE;T='暫存_螢幕'
F=sorted(x for x in os.listdir(T) if x.endswith('.CHK'));assert len(F)==50
def rd(f,E,n):
    k=rdblib.RDI_KEY^rdblib.generate_key(n);a=(E[n][1]-BASE)*512;f.seek(a);c=struct.unpack_from('<I',bytes(crypt(f.read(32),k)),24)[0];t=32+c;t+=-t%4;f.seek(a);return zlib.decompress(bytes(crypt(f.read(t),k))[32:32+c])
d,eo,E=K.rdi(p);X={e[0]:e for e in E};f=open(r,'rb')
if sys.argv[1]=='比':
    k,n=map(int,sys.argv[2].split('/'))
    for x in F[k::n]:
        src=f'{B}/TheShow球場/輸出/{x}' if x[0]=='D' else f'燈_25看台修/{x}';a=hashlib.md5(rd(f,X,x)).hexdigest();print(x,'旗標',X[x][3],'一致' if a==hashlib.md5(open(src,'rb').read()).hexdigest() else '不同!!',flush=True)
    sys.exit()
size=os.path.getsize(r);S=K.segs(E,f);assert all(s[3] for s in S);KP=[s for s in S if s[2] not in F]
j=json.load(open(B+'/libs/stamp_slot.json'));q=j['sector'];q=(q-BASE if q>=BASE else q)*512;KP.append((q,q+j['size'],'stamp',True,0,0));KP.sort()
H=[[-(-x//512)*512,y] for x,y in K.holes(KP,size)];H=[h for h in H if h[0]>=1<<20];d=bytearray(d);ix={e[0]:i for i,e in enumerate(E)};W=[]
print('可用MB',sum(y-x for x,y in H)//10**6,'要放MB',sum(os.path.getsize(f'{T}/{n}') for n in F)//10**6)
for n in sorted(F,key=lambda n:-os.path.getsize(f'{T}/{n}')):
    L=-(-os.path.getsize(f'{T}/{n}')//512)*512;h=min((h for h in H if h[1]-h[0]>=L),key=lambda h:h[1]-h[0],default=None);assert h,'空位不夠 '+n
    src='螢幕換完_25座/'+n;z=os.path.getsize(src);W.append((n,h[0],L));struct.pack_into('<IIB',d,eo+9*ix[n],BASE+h[0]//512,(z+3)&~3,32);h[0]+=L
print('排得下')
if sys.argv[1]!='裝':sys.exit()
assert subprocess.run(['pgrep','-f','s2arm-host'],capture_output=True).returncode==1,'模擬器還開著'
bk=B+'/備份_裝大螢幕前_1229';os.makedirs(bk,exist_ok=True)
if not os.path.exists(bk+'/RES10.RDB'):subprocess.run(['cp','-c',r,bk+'/RES10.RDB'],check=True);shutil.copy2(p,bk)   # APFS 複本，不佔空間
assert os.path.getsize(bk+'/RES10.RDB')==size
with open(r,'r+b') as w:
    for n,o,L in W:
        s=bytearray(open(f'{T}/{n}','rb').read());struct.pack_into('<I',s,28,o//512);e=bytes(crypt(bytes(s),rdblib.RDI_KEY^rdblib.generate_key(n)));w.seek(o);w.write(e+b'\0'*(L-len(e)))
    w.flush();os.fsync(w.fileno())
open(p+'.tmp','wb').write(bytes(crypt(bytes(d),rdblib.RDI_KEY)));os.replace(p+'.tmp',p)
_,_,E2=K.rdi(p);assert [e for e in E2 if e[0] not in F]==[e for e in E if e[0] not in F];Y={e[0]:e for e in E2};f=open(r,'rb')
for n in F:assert hashlib.md5(rd(f,Y,n)).hexdigest()==open(f'{T}/{n}.md5').read(),n
S2=sorted(K.segs(E2,f)+[KP[[k[2] for k in KP].index('stamp')]]);ov=[(a[2],b[2]) for a,b in zip(S2,S2[1:]) if b[0]<a[1] and b[0]!=a[0]]
print('已寫入，回讀 50 檔一致；重疊',ov,'大小',os.path.getsize(r),'次方值',K.shift(r))
