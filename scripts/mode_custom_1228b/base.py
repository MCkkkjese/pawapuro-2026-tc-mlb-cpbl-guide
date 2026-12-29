import sys,re,struct,zlib,time
R='/Volumes/威中Mac/實況野球2026'
sys.path[:0]=['.',R+'/TheShow球場']
import 空位 as K;from 空位 import rdblib,crypt
D0='/Volumes/威中Mac/實況野球2026/拆包遊戲/pawapuro2026/repack_romfs/cdvdroot/RES00.RDB'
E=[e for e in K.rdi(R+'/模式測試/mods/S2Arm_Stadium_Mod/romfs/cdvdroot/RES00.RDI')[2] if e[1]<rdblib.RES10_SECTOR_BASE and e[2]]
f=open(D0,'rb')
def rd0(e):
  k=rdblib.RDI_KEY^rdblib.generate_key(e[0]);q=e[1]*512;f.seek(q)
  if e[3]!=32:
    s=bytes(crypt(f.read(32+e[2]+(-e[2]%4)),k));return s[32:32+e[2]]
  c=struct.unpack_from('<I',bytes(crypt(f.read(32),k)),24)[0];f.seek(q);t=32+c;t+=-t%4;return zlib.decompress(bytes(crypt(f.read(t),k))[32:32+c])
