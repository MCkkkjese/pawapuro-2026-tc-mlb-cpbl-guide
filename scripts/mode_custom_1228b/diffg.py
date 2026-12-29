# 測試版跟正式版不同的檔案 → inst/（安裝用）；加 check 則安裝後逐檔比對
import sys,os,struct,zlib,shutil
B='/Volumes/威中Mac/實況野球2026';sys.path.insert(0,B+'/TheShow球場')
import 空位 as K;from 空位 import rdblib,crypt
X='/mods/S2Arm_Stadium_Mod/romfs/cdvdroot';T=B+'/模式測試'+X;R='/Volumes/威中Mac/本地switch/games/2026-2027'+X
a=K.rdi(T+'/RES00.RDI')[2];b=K.rdi(R+'/RES00.RDI')[2];BASE=rdblib.RES10_SECTOR_BASE
def g(D,E,n):
  e=E[n];k=rdblib.RDI_KEY^rdblib.generate_key(n)
  with open(D+'/RES10.RDB','rb') as f:
    f.seek((e[1]-BASE)*512);c=struct.unpack_from('<I',bytes(crypt(f.read(32),k)),24)[0];t=32+c;t+=-t%4;f.seek((e[1]-BASE)*512);return zlib.decompress(bytes(crypt(f.read(t),k))[32:32+c])
A={e[0]:e for e in a};C={e[0]:e for e in b}
