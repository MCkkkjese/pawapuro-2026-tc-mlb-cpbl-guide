"""python 裝圖_空位.py [apply]  把 stage/ 的繁中圖卡寫進 RES10 的空位（檔案不變大）；還原＝放回備份的 RES00.RDI"""
from concurrent.futures import ProcessPoolExecutor
import sys,os,glob,struct,zlib,time,shutil,json,subprocess
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+'/../TheShow球場')
from 空位 import *
T0=os.path.dirname(os.path.abspath(__file__));STJ=json.load(open(T0+'/stage.json'));FILES={k:k for k in STJ if k!='TOP_TITLE.CHK'}
import hashlib
def read(d,E,f,n):
    _,v,z,g=next(e for e in E if e[0]==n);a=(v-rdblib.RES10_SECTOR_BASE)*0x200;k=rdblib.RDI_KEY^rdblib.generate_key(n);f.seek(a);c=struct.unpack_from('<I',bytes(crypt(f.read(32),k)),0x18)[0];f.seek(a);t=32+c;t+=-t%4;s=bytes(crypt(f.read(t),k))[32:32+c];return zlib.decompress(s) if g==0x20 else s
def pack(j,g0):
    n,src=j;c=open(f'{T0}/stage/{src}.z','rb').read();b=zlib.decompress(c);assert g0==0x20,(n,g0);assert len(b)==STJ[n][0]
    hd=bytearray(32);nm=n.encode()[:23];hd[:len(nm)]=nm;struct.pack_into('<II',hd,0x18,len(c),0);s=bytes(hd)+c;return n,s+b'\0'*(-len(s)%4),(len(b),hashlib.md5(b).hexdigest()),0x20
KEEPN=int(os.environ.get('KEEPN','99'))   # 最多保留幾份舊備份可還原（空位不夠時調小）
def main(ap):
    assert not ap or subprocess.run(['pgrep','-f','s2arm-host'],capture_output=True).returncode==1,'模擬器還開著'
    p,r=D+'/RES00.RDI',D+'/RES10.RDB';size=os.path.getsize(r);d,eo,E=rdi();d=bytearray(d);ix={e[0]:i for i,e in enumerate(E)};f=open(r,'rb');S=segs(E,f);assert all(s[3] for s in S),'有表頭不符'
    for n in [n for n in FILES if n not in ix]:del FILES[n]
    j=json.load(open(H+'/../libs/stamp_slot.json'));a=(j['sector']-rdblib.RES10_SECTOR_BASE)*0x200 if j['sector']>=rdblib.RES10_SECTOR_BASE else j['sector']*0x200;print('版本圖保留區',a,a+j['size'],'檔尾',size);S.append((a,a+j['size'],'stamp',True,0,0));S.sort()
    NEED=sum(os.path.getsize(f'{T0}/stage/{k}.z')+600 for k in FILES)
    # 最近的備份也避開，讓舊備份仍可還原
    old=sorted(set(glob.glob(H+'/../**/backup*/RES00.RDI',recursive=True)+glob.glob(H+'/../**/*RES00*',recursive=True)+glob.glob(H+'/備份*/RES00.RDI')),key=os.path.getmtime)[::-1];used=list(S);n_=0
    for q in old:
        try:_,_,e2=rdi(q);s2=segs([x for x in e2 if x[1]!=E[ix[x[0]]][1]],f) if len(e2)==len(E) else []
        except Exception:continue
        t=sorted(used+[x for x in s2 if x[3]]);h=sorted((b-a for a,b in holes(t,size)),reverse=True)
        if n_>=KEEPN or not h or sum(h)<NEED*1.2:print('  較舊備份不再保證可還原：',q[-60:]);break
        used=t;n_+=1
    print('保留可還原的舊備份',n_,'份');HO=[[-(-x//0x200)*0x200,y] for x,y in holes(used,size)];W=[];J_=list(FILES.items())
    with ProcessPoolExecutor(6) as ex:PK=list(ex.map(pack,J_,[E[ix[n]][3] for n,_ in J_]))
    PK.sort(key=lambda t:-len(t[1]))
    for n,s_,b,g in PK:
        L=-(-len(s_)//0x200)*0x200;h=min((h for h in HO if h[1]-h[0]>=L),key=lambda h:h[1]-h[0],default=None);assert h,'空位不夠 '+n
        cur=h[0];h[0]+=L;sb=bytearray(s_);struct.pack_into('<I',sb,0x1c,cur//0x200);enc=bytes(crypt(bytes(sb),rdblib.RDI_KEY^rdblib.generate_key(n)));enc+=b'\0'*(L-len(enc));assert cur+L<=size
        W.append((n,cur,enc,b));struct.pack_into('<IIB',d,eo+9*ix[n],rdblib.RES10_SECTOR_BASE+cur//0x200,(b[0]+3)&~3,g)
    print('共',len(W),'檔 佔MB',sum(len(w[2]) for w in W)/1e6)
    if not ap:return print('只試算，沒有寫入')
    bk=H+'/備份_'+time.strftime('%m%d_%H%M%S');os.makedirs(bk);shutil.copy2(p,bk);print('備份',bk);keep=[e for e in E if e[0] not in FILES]
    with open(r,'r+b') as w:
        for n,o,enc,b in W:w.seek(o);w.write(enc)
        w.flush();os.fsync(w.fileno())
    f.close();f=open(r,'rb');d2=bytes(crypt(bytes(d),rdblib.RDI_KEY));open(p+'.tmp','wb').write(d2);os.replace(p+'.tmp',p)
    dd,_,E2=rdi();assert [e for e in E2 if e[0] not in FILES]==keep,'其他檔案的索引變了'
    for n,o,enc,b in W:q=read(dd,E2,f,n);assert (len(q),hashlib.md5(q).hexdigest())==b,n
    S2=segs(E2,f);assert all(s[3] for s in S2);S2.append((a,a+j['size'],'stamp',True,0,0));S2.sort();ov=[(x[2],y[2]) for x,y in zip(S2,S2[1:]) if y[0]<x[1] and y[0]!=x[0]];assert os.path.getsize(r)==size;print('回讀全部一致；其他索引未變；重疊',ov[:5],'檔案大小',size)
if __name__=='__main__':main(sys.argv[1:2]==['apply'])
