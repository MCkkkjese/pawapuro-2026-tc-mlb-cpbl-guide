"""把 stage/ 的繁中 CHK 寫進 mod 的 RES10.RDB 尾端並改 RES00.RDI。
裝圖.py        只核對，不寫入
裝圖.py apply  寫入（模擬器要先關）→ 全部讀回比對
裝圖.py undo   還原安裝前的 RES00.RDI（RDB 尾端多出的資料不影響遊戲）
每次安裝都接在 RDB 尾端；TOP_TITLE 由 stamp_version.py 寫。"""
import sys,os,json,struct,time,shutil,zlib,hashlib,subprocess
from multiprocessing import Pool
import live
from live import Live,crypt,T,rdblib
P=T.MOD_DIR+'/RES00.RDI';B=T.MOD_DIR+'/RES10.RDB';LIM=5*2**30;REC='圖片區.json';S0=rdblib.RES10_SECTOR_BASE;SKIP={'TOP_TITLE.CHK'}
def chk(a):
    k,(n,m)=a;o=Live().read(k);z=zlib.decompress(open(f'stage/{k}.z','rb').read());return k,len(o)==n==len(z),hashlib.md5(o).hexdigest()==m,hashlib.md5(z).hexdigest()
def back(a):
    k,m=a;return k if hashlib.md5(Live().read(k)).hexdigest()!=m else None
if __name__=='__main__':
    mode=sys.argv[1] if len(sys.argv)>1 else ''
    if mode and subprocess.run(['pgrep','-f','s2arm-host'],capture_output=True).returncode==0:sys.exit('模擬器還開著，請先關閉遊戲。')
    if mode=='undo':
        r=json.load(open(REC));shutil.copy2(r['備份'],P+'.tmp');os.replace(P+'.tmp',P);sys.exit('已還原 '+r['備份'])
    st={k:v for k,v in json.load(open('stage.json')).items() if k not in SKIP}
    with Pool(8) as p:R=p.map(chk,list(st.items()),chunksize=8)
    bad=[r[0] for r in R if not(r[1] and r[2])];md={r[0]:r[3] for r in R};print('核對',len(R),'與現行不符',len(bad),bad[:5])
    if bad:sys.exit('中止')
    raw=bytearray(crypt(open(P,'rb').read(),rdblib.RDI_KEY));f,e,n=T.parse_rdi_layout(raw);old=bytes(raw);size=os.path.getsize(B)
    fl={k:struct.unpack_from('<IIB',raw,e+n[k]*9) for k in st};assert all(v[2]==0x20 and v[1]==(st[k][0]+3)&~3 for k,v in fl.items()),[k for k,v in fl.items() if v[2]!=0x20][:5]
    tot=sum((os.path.getsize(f'stage/{k}.z')+32+511)//512*512 for k in st);start=(size+511)//512
    print('需要',round(tot/1e6),'MB；裝完',start*512+tot,'安全線',LIM,'剩',LIM-start*512-tot);assert start*512+tot<LIM
    if mode!='apply':sys.exit()
    bk=P+f'.bak_before_img_{int(time.time())}';shutil.copy2(P,bk);print('RDI 備份',bk);sec=start;pos={}
    with open(B,'r+b') as h:
        h.seek(sec*512)
        for k in sorted(st):
            z=open(f'stage/{k}.z','rb').read();hd=bytearray(32);nm=k.encode()[:23];hd[:len(nm)]=nm;struct.pack_into('<II',hd,0x18,len(z),sec)
            d=bytes(hd)+z;d+=b'\0'*(-len(d)%4);h.write(crypt(d,rdblib.RDI_KEY^rdblib.generate_key(k)));h.write(b'\0'*(-len(d)%512));pos[k]=sec;sec+=(len(d)+511)//512
        h.flush();os.fsync(h.fileno())
    for k,s in pos.items():struct.pack_into('<IIB',raw,e+n[k]*9,S0+s,fl[k][1],0x20)
    open(P+'.tmp','wb').write(crypt(bytes(raw),rdblib.RDI_KEY));os.replace(P+'.tmp',P)
    json.dump({'備份':bk,'起':start,'迄':sec,'數':len(pos)},open(REC,'w'),ensure_ascii=False)
    c=crypt(open(P,'rb').read(),rdblib.RDI_KEY);w={e+n[k]*9+i for k in st for i in range(9)};assert len(c)==len(old) and all(i in w for i in range(len(c)) if c[i]!=old[i])
    with Pool(8) as p:x=[k for k in p.map(back,[(k,md[k]) for k in st],chunksize=8) if k]
    print('讀回不一致',len(x),x[:5],'；RDB',os.path.getsize(B))
