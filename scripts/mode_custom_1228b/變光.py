# 變光.py 檔號 "格=倍率 …"：改 scn2 的夜間參數（兩段一起）→ 變/
import sys,struct,glob,os,re
k=sys.argv[1];S=[x.split('=') for x in sys.argv[2:]]
for f in glob.glob(f'scn2/SCN_{k}N*.CHK'):
    b=bytearray(open(f,'rb').read());i=b.find(b'LPRM')+32
    for j,m in S:
        for q in(int(j),int(j)+11):
            v=struct.unpack_from('<f',b,i+4*q)[0];struct.pack_into('<f',b,i+4*q,v*float(m) if v else float(m))
    open('變/'+os.path.basename(f),'wb').write(b)
