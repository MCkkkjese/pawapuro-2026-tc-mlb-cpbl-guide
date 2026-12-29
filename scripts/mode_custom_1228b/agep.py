import sys;sys.path[:0]=['t30','.']
import st,mem,struct,collections
sys.argv=['x']
import importlib.util
sp=importlib.util.spec_from_file_location('mx','名單修.py');M=importlib.util.module_from_spec(sp);sp.loader.exec_module(M)
D='/Volumes/威中Mac/實況野球2026/模式測試/mods/S2Arm_Stadium_Mod/romfs/cdvdroot'
import 空位 as K,zlib
from 空位 import rdblib,crypt
K.D=D;d,eo,E=K.rdi(D+'/RES00.RDI');f=open(D+'/RES10.RDB','rb')
def rd(N):
  e=next(e for e in E if e[0]==N);k=rdblib.RDI_KEY^rdblib.generate_key(N);o=(e[1]-rdblib.RES10_SECTOR_BASE)*512
  f.seek(o);h=bytes(crypt(f.read(32),k));c=struct.unpack_from('<I',h,24)[0];t=32+c;t+=-t%4;f.seek(o);return zlib.decompress(bytes(crypt(f.read(t),k))[32:32+c])
R={}
for N in('SEN_SCS.CHK','SEN_OB.CHK','SEN_JPN.CHK'):
  b=rd(N)
  for i in range((len(b)-32)//524):
    r=b[32+i*524:][:524];R[struct.unpack_from('<I',r,0x10c)[0]]=r
S,T,X,x=st.load();pool=mem.rd(S,1363*0x1278);n=0;c=collections.Counter()
for i in range(1363):
  e=pool[i*0x1278:][:0x1278];k=struct.unpack_from('<I',e,0x10c)[0]
  if k in R and struct.unpack_from('<I',e,0xc54)[0]:
    r=R[k];c[(e[0x128]-r[0x128])]+=1
    if n<26:n+=1;print(M.txt(r[84:168]),M.txt(r[168:252]),'名單',126-r[0x128],'歲',r[0x120:0x134].hex(),'季中',e[0x120:0x134].hex())
print(c.most_common(12))
D=[]
for i in range(1363):
  e=pool[i*0x1278:][:0x1278];k=struct.unpack_from('<I',e,0x10c)[0]
  if k in R and struct.unpack_from('<I',e,0xc54)[0]:
    s=e[0x128]-R[k][0x128]
    D.append((s,R[k],e))
D1=[d for d in D if d[0]]
print(len(D1))
for w,ix in(('名單',1),('季中',2)):
  for bit in range(0xfc*8,0x20c*8):
    for wd in range(6,13):
      v=[int.from_bytes(d[ix][bit//8:bit//8+4],'little')>>(bit%8)&((1<<wd)-1) for d in D1]
      for sg in(1,-1):
        if len({x-sg*d[0] for x,d in zip(v,D1)})==1:print(w,hex(bit//8),bit%8,wd,sg,v[0]-sg*D1[0][0])
import collections
z=[d for d in D if not d[0]]
print('沒平移的檔案 id 範圍',min(struct.unpack_from('<I',d[1],0x10c)[0] for d in z),max(struct.unpack_from('<I',d[1],0x10c)[0] for d in z),'平移的',min(struct.unpack_from('<I',d[1],0x10c)[0] for d in D1),max(struct.unpack_from('<I',d[1],0x10c)[0] for d in D1))
for s,r,e in D1[:5]:print(s,struct.unpack_from('<I',r,0x10c)[0],r[0xfc:0x20c].hex())
