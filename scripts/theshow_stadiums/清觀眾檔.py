"""python 清觀眾檔.py  由原廠 T 檔產生「舊看台樓梯、椅子、舊觀眾全部清空」的版本到 輸出/（與芬威同一套做法）
舊工具用 000…20 e5 當特徵碼，那是神戶檔的長度，其他底檔都找不到；這裡改用區塊名稱找"""
import sys,os;H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H,H+'/../球場工具v2',H+'/../libs',H+'/../球場預覽',H+'/../實況野球3D球場工具',H+'/../實況野球3D球場工具/mlb_3d_models']
import struct,gds,inject_fenway_perfect as F
from 裝球場 import ST,NEW,rdi;import 別名
def clean(r):
    b=bytearray(F.hide_crowd_and_chairs_t_chk(r));i=b.find(b'000\0\0\0\0\0');assert 0<i<256;sz=struct.unpack_from('<I',b,i+8)[0];assert b[i+sz:i+sz+4]==b'001\0';n=struct.unpack_from('<I',r,i+16)[0];struct.pack_into('<II',b,i+16,0,0);m=0
    for o in range(i+0x1c,i+sz-16,4):
        x,y,z,w=struct.unpack_from('<4f',b,o)
        if w==0 and b[o+12:o+16]==b'\0\0\0\0' and -400<x<400 and -400<z<400 and -20<y<150 and (abs(x)>1.5 or abs(z)>1.5):struct.pack_into('<f',b,o+4,-500.);m+=1
    assert len(b)==len(r);return bytes(b),n,m
if __name__=='__main__':
    N={e[0] for e in rdi()[2]};B=None
    for c,(s,k) in ST.items():
        for d in 'DN':
            n=f'{d}{s}T.CHK'
            if n not in N|NEW or len(sys.argv)>1 and c not in sys.argv[1].split(','):continue
            if s in 別名.FULL:open(f'{H}/輸出/{d}{s}M.CHK','wb').write(gds.raw(f'{d}{s}M.CHK',0))
            b,q,m=clean(gds.raw(n,0));cur=gds.raw(n,1) if n in N else b;open(f'{H}/輸出/{n}','wb').write(b);print(c,n,'原觀眾區塊',q,'→ 0；沉下角點',m,'與現行不同',sum(x!=y for x,y in zip(cur,b)))
    print('觀眾檔變體',[n for n in sorted(N) if any(n.startswith('SPECT'+k) and n[7:-4] in('HS','NM') for _,k in ST.values())])
