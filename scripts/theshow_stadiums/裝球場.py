"""python 裝球場.py [apply]  把 輸出/ 的球場寫進 RES10 的空位（檔案不變大）；還原＝放回備份的 RES00.RDI"""
from concurrent.futures import ProcessPoolExecutor
import re,sys,os,glob,struct,zlib,time,shutil,json,subprocess
from 空位 import *
import 別名
ST=dict(BOS=('KOBE','KB'),NYY=('KURASHIKI','KR'),LAD=('MATSUYAMA','MT'),CHC=('IRIS','IR'),SF=('UNIV','UN'),ATL=('PFONE1','P1'),PHI=('PFONE2','P2'),NYM=('SCHOOL','SL'),SD=('KASENJIKI','KK'),SEA=('DECK','DK'),HOU=('MALL','ML'),LAA=('BLUE','BL'),BAL=('SHIMIN','SH'),COL=('AZUMA','AZ'),ARZ=('PFONE4','P4'),CLE=('BOCCYAN','YM'),MIL=('AQUA','AQ'),PIT=('PFONE3','P3'),DET=('HEATH','HT'),TOR=('KENAF','KN'),TEX=('ERICA','ER'),MIN=('NUTMEG','NM'),STL=('CROWN','CW'),CIN=('SALVIA','SV'),KC=('RADISH','RD'))
NEW={d+s+x+'.CHK' for d,L in(('N',('UNIV','DECK','MALL','AQUA','ERICA','NUTMEG')),('D',('PFONE4','RADISH'))) for s in L for x in('','M','T')}   # 索引檔原本沒有的檔名（只有日間或夜間的球場）
FILES={}   # 第二個參數＝球場代碼（逗號分隔），不給＝除芬威外全部
for c_ in (sys.argv[2].split(',') if len(sys.argv)>2 else [k for k in ST if k!='BOS']):
    s_,k_=ST[c_]
    if 1:   # 1224c 起芬威也一起裝座標表、觀眾、清空的舊觀眾檔
        for x_ in('D','N','C','GDS'):
            if os.path.exists(f'{H}/輸出/{x_}{s_}.CHK'):FILES[f"{x_}{別名.gdsfile(s_) if x_=='GDS' else s_}.CHK"]=f'{x_}{s_}.CHK'
        for y_ in('','HS','NM'):FILES[f'SPECT{k_}{y_}.CHK']=f'SPECT_{s_}.CHK'   # HS＝高校、NM＝另一種模式，同一套座位
        for x_ in 'DN':   # 舊看台樓梯與舊觀眾清空（清觀眾檔.py）
            for t_ in('T','M') if s_ in 別名.FULL else 'T':
                if os.path.exists(f'{H}/輸出/{x_}{s_}{t_}.CHK'):FILES[f'{x_}{s_}{t_}.CHK']=f'{x_}{s_}{t_}.CHK'
    else:
        for x_ in 'DN':FILES[f'{x_}{s_}.CHK']=f'{x_}{s_}.CHK'
for x_ in sorted(os.listdir(H+'/輸出/鏡頭')) if len(sys.argv)<=3 or sys.argv[3]!='無鏡頭' else []:   # 改過的過場鏡頭（所有球場共用）；CFBACKFC 維持原版
    if x_.endswith('.CHK') and x_!='CFBACKFC.CHK':FILES[x_]='鏡頭/'+x_
for x_ in sorted(os.listdir(H+'/輸出/光線')) if '光線' in sys.argv or len(sys.argv)<=3 else []:   # 光線.py：只有我們的球場在用的 SCN 組
    if x_.endswith('.CHK'):FILES[x_]='光線/'+x_
if os.environ.get('MENU'):   # MENU=1：連同選單圖（選單圖.py 組 的成品）一起裝
    for x_ in sorted(os.listdir(H+'/輸出/選單')):
        if x_.endswith('.CHK'):FILES[x_]='選單/'+x_
if os.environ.get('SEN'):   # SEN=1：球種空白修正檔
    for x_ in sorted(os.listdir(H+'/輸出/球種')):
        if x_.endswith('.CHK'):FILES[x_]='球種/'+x_
if os.environ.get('PICK'):FILES={k:v for k,v in FILES.items() if re.fullmatch(os.environ['PICK'],k)}   # PICK=正則：只裝符合檔名的（空位碎掉時逐檔換）
def read(d,E,f,n):
    _,v,z,g=next(e for e in E if e[0]==n);a=(v-rdblib.RES10_SECTOR_BASE)*0x200;k=rdblib.RDI_KEY^rdblib.generate_key(n);f.seek(a);c=struct.unpack_from('<I',bytes(crypt(f.read(32),k)),0x18)[0];f.seek(a);t=32+c;t+=-t%4;s=bytes(crypt(f.read(t),k))[32:32+c];return zlib.decompress(s) if g==0x20 else s
def pack(j,g0):
    n,src=j;b=open(f'{H}/輸出/{src}','rb').read();g=0x20 if g0&0x40 else g0;assert g in(0,0x20),(n,g0);c=zlib.compress(b,6) if g==0x20 else b
    hd=bytearray(32);nm=n.encode()[:23];hd[:len(nm)]=nm;struct.pack_into('<II',hd,0x18,len(c),0);s=bytes(hd)+c;return n,s+b'\0'*(-len(s)%4),b,g
KEEPN=int(os.environ.get('KEEPN','99'))   # 最多保留幾份舊備份可還原（空位不夠時調小）
def main(ap):
    assert not ap or subprocess.run(['pgrep','-f','s2arm-host'],capture_output=True).returncode==1,'模擬器還開著'
    p,r=D+'/RES00.RDI',D+'/RES10.RDB';size=os.path.getsize(r);d,eo,E=rdi();add=sorted(NEW&set(FILES)-{e[0] for e in E});old_=E
    if add:d,eo,E=parse(extend(d,add));assert [e for e in E if e[0] not in add]==old_;print('索引加入新檔名',len(add),add,'長度',len(d))
    d=bytearray(d);ix={e[0]:i for i,e in enumerate(E)};f=open(r,'rb');S=segs(E,f);assert all(s[3] for s in S),'有表頭不符'
    for n in [n for n in FILES if n not in ix]:print('索引沒有，略過',n);del FILES[n]
    j=json.load(open(H+'/../libs/stamp_slot.json'));a=(j['sector']-rdblib.RES10_SECTOR_BASE)*0x200 if j['sector']>=rdblib.RES10_SECTOR_BASE else j['sector']*0x200;print('版本圖保留區',a,a+j['size'],'檔尾',size);S.append((a,a+j['size'],'stamp',True,0,0));S.sort()
    # 最近的備份也避開，讓舊備份仍可還原
    old=sorted(set(glob.glob(H+'/../**/backup*/RES00.RDI',recursive=True)+glob.glob(H+'/../**/*RES00*',recursive=True)+glob.glob(H+'/備份*/RES00.RDI')),key=os.path.getmtime)[::-1];used=list(S);n_=0
    for q in old:
        try:_,_,e2=rdi(q);s2=segs([x for x in e2 if x[1]!=E[ix[x[0]]][1]],f) if all(x[0] in ix for x in e2) else []
        except Exception:continue
        t=sorted(used+[x for x in s2 if x[3]]);h=sorted((b-a for a,b in holes(t,size)),reverse=True)
        if n_>=KEEPN or not h or h[0]<420e6:print('  較舊備份不再保證可還原：',q[-60:]);break
        used=t;n_+=1
    print('保留可還原的舊備份',n_,'份');HO=[[-(-x//0x200)*0x200,y] for x,y in holes(used,size)];W=[];J_=list(FILES.items())
    with ProcessPoolExecutor(3) as ex:PK=list(ex.map(pack,J_,[E[ix[n]][3] for n,_ in J_]))
    PK.sort(key=lambda t:-len(t[1]))
    for n,s_,b,g in PK:
        L=-(-len(s_)//0x200)*0x200;h=min((h for h in HO if h[1]-h[0]>=L),key=lambda h:h[1]-h[0],default=None);assert h,'空位不夠 '+n
        cur=h[0];h[0]+=L;sb=bytearray(s_);struct.pack_into('<I',sb,0x1c,cur//0x200);enc=bytes(crypt(bytes(sb),rdblib.RDI_KEY^rdblib.generate_key(n)));enc+=b'\0'*(L-len(enc));assert cur+L<=size
        W.append((n,cur,enc,b));struct.pack_into('<IIB',d,eo+9*ix[n],rdblib.RES10_SECTOR_BASE+cur//0x200,(len(b)+3)&~3,g);print(n,'解開',len(b),'佔',L,'@',cur,'旗標',hex(E[ix[n]][3]),'→',hex(g))
    print('共',len(W),'檔 佔MB',sum(len(w[2]) for w in W)/1e6)
    if not ap:return print('只試算，沒有寫入')
    bk=H+'/備份_'+time.strftime('%m%d_%H%M%S');os.makedirs(bk);shutil.copy2(p,bk);print('備份',bk);keep=[e for e in E if e[0] not in FILES]
    with open(r,'r+b') as w:
        for n,o,enc,b in W:w.seek(o);w.write(enc)
        w.flush();os.fsync(w.fileno())
    f.close();f=open(r,'rb');d2=bytes(crypt(bytes(d),rdblib.RDI_KEY));open(p+'.tmp','wb').write(d2);os.replace(p+'.tmp',p)
    dd,_,E2=rdi();assert [e for e in E2 if e[0] not in FILES]==keep,'其他檔案的索引變了'
    for n,o,enc,b in W:assert read(dd,E2,f,n)==b,n
    S2=segs(E2,f);assert all(s[3] for s in S2);S2.append((a,a+j['size'],'stamp',True,0,0));S2.sort();ov=[(x[2],y[2]) for x,y in zip(S2,S2[1:]) if y[0]<x[1] and y[0]!=x[0]];assert os.path.getsize(r)==size;print('回讀全部一致；其他索引未變；重疊',ov[:5],'檔案大小',size)
if __name__=='__main__':main(sys.argv[1:2]==['apply'])
