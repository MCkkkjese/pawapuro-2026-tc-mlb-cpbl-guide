"""讀 GDS*.CHK 球場設定（文字 XOR 0x5F）。get(名稱, live=1 讀現行/0 讀原版)"""
import sys,os,re,zlib,struct;H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H,H+'/../libs',H+'/../球場預覽']
import rdblib,別名;from 空位 import rdi,D;from fast import crypt
_X=None
def raw(n,live=1):
    global _X
    if live:
        E={e[0]:e for e in rdi()[2]};_,v,z,g=E[n]
        if v>=rdblib.RES10_SECTOR_BASE:
            k=rdblib.RDI_KEY^rdblib.generate_key(n);f=open(D+'/RES10.RDB','rb');a=(v-rdblib.RES10_SECTOR_BASE)*0x200;f.seek(a);c=struct.unpack_from('<I',bytes(crypt(f.read(32),k)),0x18)[0];f.seek(a);t=32+c;t+=-t%4;s=bytes(crypt(f.read(t),k))[32:32+c];return zlib.decompress(s) if g==0x20 else s
    _X=_X or rdblib.RdiIndex();return _X.read_chk(別名.name(n))[1]
def text(b):return bytes(c^0x5f for c in b[32:])
def get(n,live=1):
    o={}
    for l in text(raw(n,live)).decode('latin1').split('\n'):
        m=re.match(r'\s*([A-Z]\w+)\s+(.*)',l.strip())
        if m:o[m[1]]=m[2].strip()
    return o
