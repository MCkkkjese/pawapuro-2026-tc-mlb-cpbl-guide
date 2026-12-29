"""※1224d 起現行遊戲已是中文圖；重做字卡時要先 export LIVE_RDI=TheShow球場/備份_1224_034121/RES00.RDI 才讀得到日文原圖
讀現行遊戲（mod 疊加後）的 CHK。L=Live(); L.names; L.read(name)->body"""
import sys,os,struct,zlib,ctypes,numpy as np
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H+'/../libs')
import rdblib,apply_tiers_roles_2026 as T
C=ctypes.CDLL(H+'/crypt.dylib')
def crypt(d,key):
    a=np.frombuffer(d,np.uint32).copy();k=np.array(rdblib.keygen(key),np.uint32)
    C.cr(a.ctypes.data_as(ctypes.c_void_p),ctypes.c_size_t(len(a)),k.ctypes.data_as(ctypes.c_void_p));return a.tobytes()
class Live:
    def __init__(s,orig=False):
        s.orig=orig
        if orig:
            r=rdblib.RdiIndex();s.e={n:tuple(r.entries[i]) for n,i in r.name_to_idx.items()}
        else:
            raw=crypt(open(os.environ.get('LIVE_RDI') or T.MOD_DIR+'/RES00.RDI','rb').read(),rdblib.RDI_KEY);f,e,n=T.parse_rdi_layout(bytearray(raw))
            s.e={k:struct.unpack_from('<IIB',raw,e+i*9) for k,i in n.items()}
        s.names=list(s.e);s.f=open(rdblib.ROMFS_STD,'rb');s.g=s.f if orig else open(T.MOD_DIR+'/RES10.RDB','rb')
    def read(s,n):
        v,d,g=s.e[n];S=rdblib.RES10_SECTOR_BASE
        if v>=S:h=s.g;o=(v-S)*512+(rdblib.RDB1_OFF if s.orig else 0)
        else:h=s.f;o=rdblib.RDB0_OFF+v*512
        if g==0x20:
            h.seek(o);q=crypt(h.read(4096),rdblib.RDI_KEY^rdblib.generate_key(n));c=struct.unpack_from('<I',q,0x18)[0]+32
            h.seek(o);z=crypt(h.read((c+3)&~3),rdblib.RDI_KEY^rdblib.generate_key(n));return zlib.decompress(z[32:c])
        h.seek(o);return crypt(h.read((d+3)&~3),rdblib.RDI_KEY^rdblib.generate_key(n))[32:]
