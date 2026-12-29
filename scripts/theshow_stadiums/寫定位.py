"""python 寫定位.py 球場…  把 輸出/定位_*.json 的位置寫進 輸出/GDS*.CHK（只改 BENCH_POS_X/Z 的文字，長度不變）"""
import sys,re,json,gds
for n in sys.argv[1:]:
    p=f'輸出/GDS{n}.CHK';b=bytearray(open(p,'rb').read());T=gds.text(bytes(b));a=json.load(open(f'輸出/定位_{n}.json'))['pos'];L=len(b);o=[]
    for k,v in((b'X',a[0]),(b'Z',a[1])):
        g=re.search(rb'BENCH_POS_'+k+rb' ([-0-9.]+)',T);s=f'{v*10:.12f}'[:len(g[1])].encode();assert len(s)==len(g[1]) and float(s)-v*10<.1,(s,g[1]);b[32+g.start(1):32+g.end(1)]=bytes(c^0x5f for c in s);o.append(s.decode())
    assert len(b)==L;open(p,'wb').write(b);print(n,'定位點',o)
