"""python 夜間調光.py  → 輸出/光線/SCN_*N*.CHK 夜間曝光上限（1227b：黑內野修好後，原本調的夜間值會讓紅土與草皮過亮）；白天用原廠檔不動。可重複執行"""
import struct,glob,os
CAP={'13':(.066,.086),'27':(.070,.090)}
for f in sorted(glob.glob(os.path.dirname(os.path.abspath(__file__))+'/輸出/光線/SCN_??N*.CHK')):
    d=bytearray(open(f,'rb').read());i=d.find(b'LPRM')
    if i<0:print('略過',f[-16:]);continue
    c=CAP.get(os.path.basename(f)[4:6],(.078,.100))
    for r in(2,3):
        for j in(0,1):
            o=i+32+4*(13+11*r+8+j);v=struct.unpack_from('<f',d,o)[0];assert .01<v<1;struct.pack_into('<f',d,o,min(v,c[j]))
    open(f,'wb').write(d)
