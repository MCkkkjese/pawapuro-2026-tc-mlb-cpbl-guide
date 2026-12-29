"""把 1223f 那批中文圖卡換回安裝前的版本（日文；更早做的主選單中文圖卡維持中文）。
只改 RES00.RDI 裡「目前還指向那批圖片區」的項目；文字、球場、主場等都不動。
圖卡還原日文.py        只核對
圖卡還原日文.py apply  寫入（模擬器要先關）"""
import sys,os,json,struct,time,shutil,hashlib,subprocess
from multiprocessing import Pool
import live
from live import Live,crypt,T,rdblib
P=T.MOD_DIR+'/RES00.RDI';S0=rdblib.RES10_SECTOR_BASE;R=json.load(open('圖片區.json'));ST=json.load(open('stage.json'))
def tab(p):
    raw=bytearray(crypt(open(p,'rb').read(),rdblib.RDI_KEY));f,e,n=T.parse_rdi_layout(raw);return raw,e,n
def chk(a):
    k,ent,m=a;L=Live();L.e[k]=tuple(ent)
    try:return k,hashlib.md5(L.read(k)).hexdigest()==m
    except Exception as x:return k,False
if __name__=='__main__':
    ap=sys.argv[1:]==['apply'];raw,e,n=tab(P);old,e2,n2=tab(R['備份']);assert e==e2 and n==n2
    g=lambda b,k:struct.unpack_from('<IIB',b,e+n[k]*9);J=[];other=[]
    for k in ST:
        if k=='TOP_TITLE.CHK':continue
        c=g(raw,k);(J if R['起']<=c[0]-S0<R['迄'] else other).append(k)
    with Pool(8) as p:q=p.map(chk,[(k,g(old,k),ST[k][1]) for k in J],chunksize=8)
    bad=[k for k,o in q if not o];print('要還原',len(J),'；後來另外改過而不動的',other,'；安裝前資料不完整',len(bad),bad[:8])
    if bad:sys.exit('中止')
    if not ap:sys.exit()
    assert subprocess.run(['pgrep','-f','s2arm-host'],capture_output=True).returncode==1,'模擬器還開著'
    bk=P+f'.bak_before_img_jp_{int(time.time())}';shutil.copy2(P,bk);print('備份',bk);b0=bytes(raw)
    for k in J:struct.pack_into('<IIB',raw,e+n[k]*9,*g(old,k))
    open(P+'.tmp','wb').write(crypt(bytes(raw),rdblib.RDI_KEY));os.replace(P+'.tmp',P);w={e+n[k]*9+i for k in J for i in range(9)};r2=tab(P)[0];assert len(r2)==len(b0) and all(i in w for i in range(len(b0)) if r2[i]!=b0[i])
    with Pool(8) as p:q=p.map(chk,[(k,g(r2,k),ST[k][1]) for k in J],chunksize=8)
    print('讀回不符',[k for k,o in q if not o])
