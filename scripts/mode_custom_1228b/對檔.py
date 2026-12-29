# 對檔.py A的cdvdroot B的cdvdroot：RES10 內每個檔案逐一比對原始位元組
import sys;R='/Volumes/威中Mac/實況野球2026';sys.path[:0]=[R+'/TheShow球場',R+'/libs']
import 空位 as K,hashlib,struct,collections;from 空位 import rdblib
B0=rdblib.RES10_SECTOR_BASE;A,B=sys.argv[1:3]
def load(p):return {e[0]:e for e in K.rdi(p+'/RES00.RDI')[2]}
a,b=load(A),load(B);fa,fb=open(A+'/RES10.RDB','rb'),open(B+'/RES10.RDB','rb');D=collections.defaultdict(list)
for n in sorted(set(a)|set(b)):
    x,y=a.get(n),b.get(n)
    if x is None or y is None:D['只在A' if y is None else '只在B'].append(n);continue
    ix,iy=x[1]>=B0,y[1]>=B0
    if ix!=iy:D['A用mod' if ix else 'B用mod'].append(n);continue
    if not ix:
        if x!=y:D['原檔索引不同'].append(n)
        continue
    if x[2:]!=y[2:]:D['不同'].append(n);continue
    if x[1]==y[1] and False:continue
    # 長度：表頭 32 位元組＋壓縮長度（用解密後 c）
    from 空位 import crypt
    k=rdblib.RDI_KEY^rdblib.generate_key(n);px,py=(x[1]-B0)*512,(y[1]-B0)*512;fa.seek(px);fb.seek(py);h1,h2=fa.read(32),fb.read(32)
    if h1!=h2:D['不同'].append(n);continue
    c=struct.unpack_from('<I',bytes(crypt(h1,k)),24)[0] if x[3]==32 else x[2]
    if fa.read(c)!=fb.read(c):D['不同'].append(n)
for k,v in D.items():print(k,len(v),v[:12] if len(v)>60 else v)
print('總數',len(a),len(b))
