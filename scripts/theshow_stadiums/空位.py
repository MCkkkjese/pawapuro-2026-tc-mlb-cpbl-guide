"""RES10.RDB 使用狀況：現行 RDI 用到的區段、可回收空位"""
import sys,os,struct,glob;H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H+'/../球場預覽',H+'/../libs']
import rdblib;from fast import crypt
D='/Volumes/威中Mac/實況野球2026/模式測試/mods/S2Arm_Stadium_Mod/romfs/cdvdroot'
def rdi(p=D+'/RES00.RDI'):
    d=crypt(open(p,'rb').read(),rdblib.RDI_KEY);d=bytes(d);f3,fc=struct.unpack_from('<II',d,12);t2=struct.unpack_from('<I',d,36)[0];o=48+(16 if f3==2 else 8);no=struct.unpack_from(f'<{fc}I',d,o);e=o+4*fc;nb=e+fc*9+t2*8
    return d,e,[(d[nb+x:d.index(b'\0',nb+x)].decode(),)+struct.unpack_from('<IIB',d,e+9*i) for i,x in enumerate(no)]
def extend(d,new,size=0x800*230):
    """索引檔加入新檔名：名稱接在名稱區尾端（第二張表記的是名稱位置，不能移動），項目按字母順序插入；總長不可超過遊戲原本讀取的 230 塊"""
    f3,fc=struct.unpack_from('<II',d,12);t2=struct.unpack_from('<I',d,36)[0];o=48+(16 if f3==2 else 8);no=list(struct.unpack_from(f'<{fc}I',d,o));e=o+4*fc;nb=e+9*fc;ent=[bytes(d[e+9*i:e+9*i+9]) for i in range(fc)];T=bytes(d[nb:nb+8*t2]);pool=bytes(d[nb+8*t2:]);g=lambda x:pool[x:pool.index(b'\0',x)].decode()
    end=no[-1]+len(g(no[-1]))+1;assert end==max(x+len(g(x))+1 for x in no) and not any(pool[end:]);pool=pool[:end];A=[(g(x),x,q) for x,q in zip(no,ent)];have={a[0] for a in A}
    for n in new:assert n not in have;A.append((n,len(pool),struct.pack('<IIB',0,0,0x20)));pool+=n.encode()+b'\0'
    A.sort(key=lambda a:a[0].lower());h=bytearray(d[:o]);n_=len(A);struct.pack_into('<II',h,16,n_,n_);b=bytes(h)+struct.pack(f'<{n_}I',*[a[1] for a in A])+b''.join(a[2] for a in A)+T+pool;b+=b'\0'*(-len(b)%0x200);b=bytearray(b);struct.pack_into('<I',b,8,len(b));assert len(b)<=size,len(b);return bytes(b)
def parse(d):
    f3,fc=struct.unpack_from('<II',d,12);t2=struct.unpack_from('<I',d,36)[0];o=48+(16 if f3==2 else 8);no=struct.unpack_from(f'<{fc}I',d,o);e=o+4*fc;nb=e+fc*9+t2*8
    return d,e,[(d[nb+x:d.index(b'\0',nb+x)].decode(),)+struct.unpack_from('<IIB',d,e+9*i) for i,x in enumerate(no)]
def segs(E,f):
    """(起,迄,名稱)：讀每筆表頭取得真正長度"""
    o=[]
    for n,v,z,g in E:
        if v<rdblib.RES10_SECTOR_BASE or z==0:continue
        a=(v-rdblib.RES10_SECTOR_BASE)*0x200;f.seek(a);h=bytes(crypt(f.read(32),rdblib.RDI_KEY^rdblib.generate_key(n)));c,ls=struct.unpack_from('<II',h,0x18);ok=h[:len(n[:23])]==n[:23].encode();o.append((a,(a+32+(c if ok else z)+0x1ff)//0x200*0x200,n,ok,c,z))
    return sorted(o)
def shift(p=None):
    """模擬遊戲開機：由 RES10 最前 32 位元組解出每格大小的次方值，必須是 9（512 位元組）"""
    with open(p or D+'/RES10.RDB','rb') as f:return struct.unpack_from('<I',bytes(crypt(f.read(32),rdblib.RDI_KEY)),0x1c)[0]&31
def holes(S,end):
    # 檔案開頭 1 MiB 不可用：遊戲開機讀 RES10 最前 32 位元組解出每格大小（次方值必須是 9）。
    # 1224d 把 LIVE_COMM 寫在位置 0，次方值變 29，所有讀取都超出範圍（2002-3005），一開就閃退。
    end-=192<<20;p=1<<20;r=[]
    for a,b,*_ in S:
        if a>p:r.append((p,a))
        p=max(p,b)
    if end>p:r.append((p,end))
    return r
if __name__=='__main__':
    f=open(D+'/RES10.RDB','rb');end=os.path.getsize(D+'/RES10.RDB');_,_,E=rdi();S=segs(E,f);print('現行筆數',len(S),'表頭不符',[s[2] for s in S if not s[3]][:10],'使用MB',sum(b-a for a,b,*_ in S)/1e6,'總',end/1e6)
    h=holes(S,end);print('空位合計MB',sum(b-a for a,b in h)/1e6,'最大幾段MB',[(round((b-a)/1e6,1)) for a,b in sorted(h,key=lambda t:t[0]-t[1])[:14]])
    for s in S:
        if 'KOBE' in s[2] or 'AZUMA' in s[2] or 'SHIMIN' in s[2] or s[2] in('SPECTKB.CHK','SPECTAZ.CHK'):print(s[2],'佔MB',round((s[1]-s[0])/1e6,1),'解開MB',round(s[5]/1e6,1))
