"""IFF0MODL (.MOD ＋ .0.MOD) → 零件清單：每件有 頂點 P、UV、光照UV、三角形 I、貼圖名稱"""
import struct,numpy as np
from romfs import read,IDX
def chunks(b,o=16):
    out=[]
    while o+16<=len(b):
        n=b[o:o+8].rstrip(b'\0').decode('latin1');c,z=struct.unpack_from('<II',b,o+8);z=0 if n=='IFF0VERS' and c>1<<20 else z;out.append((n,c,z,o+16));o+=16+z
    return out
def load(path,verbose=0):
    b=read(path+'.MOD');g=read(path+'.0.MOD') if path+'.0.MOD' in IDX else b
    C={n:(c,z,o) for n,c,z,o in chunks(b)};G=chunks(g)
    n,_,o=C['CLAS_VBO'];V=[struct.unpack_from('<IIHHi',b,o+64*i) for i in range(n)]
    vb=[x for x in G if x[0]=='VOID_VBO'];eb=[x for x in G if x[0]=='VOID_EBO']
    S={}
    for (cnt,stream,stride,grp,_),(nm,c,z,oo) in zip(V,vb):S[grp,stream]=(np.frombuffer(g,np.uint8,cnt*stride,oo).reshape(cnt,stride),stride)
    E=[np.frombuffer(g,np.uint16,x[1],x[3]) for x in eb]
    ST={}
    for (gr,st),(a,s) in S.items():ST.setdefault(gr,{})[st]=s
    nt,z,o=C['STRGTEXN'];tex=[x.decode('latin1') for x in b[o:o+z].split(b'\0')][:nt]
    np_,_,po=C['VOIDPRMS'];po+=16
    nm,_,mo=C['INT0MREF'];M=[]
    for i in range(nm):
        h,_,k,_,a,_=struct.unpack_from('<6I',b,mo+24*i);p=[]
        for q in range(a,a+k):
            r=struct.unpack_from('<IIIIIIII II',b,po+40*q);f=struct.unpack_from('<4f',b,po+40*q+8);p.append((r[0],r[2],r[4],r[6],f))
        M.append((h,p))
    o=C['STRGLAYR'][2] if 'STRGLAYR' in C else 0;lay=[x.decode() for x in b[o+16:o+C['STRGLAYR'][1]].split(b'\0') if x] if o else []
    if lay and len(lay[0])==1 and ord(lay[0])<32:lay=lay[1:]
    fl=np.frombuffer(b,np.uint8,4*nm,C['VOIDDFLG'][2]+16).reshape(-1,4) if 'VOIDDFLG' in C else None
    nd,_,do=C['INT0DRBL'];base=C['VOIDDRBL'][2];D=[]
    for i in range(nd):
        idx,_,off,_=struct.unpack_from('<4I',b,do+16*i);r=struct.unpack_from('<64I',b,base+off) if base+off+256<=len(b) else None
        D.append((idx,off,r))
    G=[]
    if 'INT0DGRP' in C:
        n,_,o=C['INT0DGRP']      # 圖層→零件區段：(件數, 起點)
        q=[struct.unpack_from('<4I',b,o+16*k) for k in range(n)];G=[(x[2],x[0]) for x in q]
    return dict(G=G,V=V,S=S,E=E,ST=ST,tex=tex,M=M,D=D,lay=lay,fl=fl)
if __name__=='__main__':
    import collections
    m=load('NSW/STADIUMS/BOS/SCENE');print(m['ST']);print([len(e) for e in m['E']],m['lay'],[ (k,v[0].shape) for k,v in m['S'].items()][:3])
    for i in list(range(0,14))+list(range(85,120))+list(range(238,249)):
        idx,off,r=m['D'][i]
        if r is None:print(i,idx,off,'越界');continue
        bv=r[15];print(i,idx,hex(off),'lay',m['fl'][i],'nv',r[3],'ni',r[12],'fi',r[13],'bv',bv,[ (r[k]/bv if bv else r[k]) for k in(32,39,46)],hex(r[1]),hex(r[10]),hex(r[11]),r[4:10], [m['tex'][p[1]] for p in m['M'][i][1] if p[3]==0x12345 or p[2]==0x12345][:3])
    print([(hex(p[0]),p[1],p[2],hex(p[3]),p[4]) for p in m['M'][60][1]])
