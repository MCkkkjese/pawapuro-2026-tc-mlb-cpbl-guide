"""tin.py 檔名=路徑 …  只寫進測試副本"""
import sys,os,struct,zlib;A=sys.argv[1:];sys.path.insert(0,'/Volumes/威中Mac/實況野球2026/TheShow球場')
import 空位 as K;from 空位 import *
K.D='/Volumes/威中Mac/實況野球2026/模式測試/mods/S2Arm_Stadium_Mod/romfs/cdvdroot';p=K.D+'/RES00.RDI';r=K.D+'/RES10.RDB';assert '模式測試' in p
d,eo,E=K.rdi(p);d=bytearray(d);ix={e[0]:i for i,e in enumerate(E)};f=open(r,'r+b');S={s[2]:s for s in segs(E,f)}
for a in A:
  n,q=a.split('=');b=open(q,'rb').read();g=E[ix[n]][3];g=0x20 if g&0x40 else g;c=zlib.compress(b,6) if g==0x20 else b
  h=bytearray(32);m=n.encode()[:23];h[:len(m)]=m;o,e=S[n][:2];L=-(-(32+len(c))//512)*512
  if L>e-o:
    H=min((h for h in holes(sorted(S.values()),os.path.getsize(r)) if h[1]-h[0]>=L+512),key=lambda h:h[1]-h[0]);o=-(-H[0]//512)*512;print('搬',n)
  S[n]=(o,o+L,n,True,0,0);struct.pack_into('<II',h,0x18,len(c),o//512);s=bytes(h)+c;s+=b'\0'*(-len(s)%4);z=bytes(crypt(s,rdblib.RDI_KEY^rdblib.generate_key(n)));f.seek(o);f.write(z+b'\0'*(L-len(z)))
  struct.pack_into('<IIB',d,eo+9*ix[n],rdblib.RES10_SECTOR_BASE+o//512,(len(b)+3)&~3,g);print(n,o,L)
f.close();open(p,'wb').write(bytes(crypt(bytes(d),rdblib.RDI_KEY)))
