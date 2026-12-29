import sys;sys.path.insert(0,'.')
import farm as F,struct,re,collections,zlib,pickle
K=F.K;D='/Volumes/威中Mac/實況野球2026/模式測試/mods/S2Arm_Stadium_Mod/romfs/cdvdroot';K.D=D
from 空位 import rdblib,crypt
d,eo,E=K.rdi(D+'/RES00.RDI');f=open(D+'/RES10.RDB','rb')
def rdf(e):
  k=rdblib.RDI_KEY^rdblib.generate_key(e[0]);f.seek((e[1]-rdblib.RES10_SECTOR_BASE)*512);h=bytes(crypt(f.read(32),k));c=struct.unpack_from('<I',h,24)[0];f.seek((e[1]-rdblib.RES10_SECTOR_BASE)*512);t=32+c;t+=-t%4;return zlib.decompress(bytes(crypt(f.read(t),k))[32:32+c])
A={}
for e in E:
  if re.match(r'SEN.*CHK|.*DRFT.*|.*DRAFT.*',e[0]) and e[0] not in A:
    try:A[e[0]]=rdf(e)
    except Exception as x:pass
pickle.dump(A,open('sen.pkl','wb'))
