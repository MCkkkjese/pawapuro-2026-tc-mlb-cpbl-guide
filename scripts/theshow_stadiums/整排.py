"""python 整排.py [apply]  把我們自己的檔案（25 座球場＋選單＋鏡頭＋光線＋球種）全部重新排位置再寫入：空位碎掉、逐批裝不下時用。
其他檔案（含日職球場）不搬、不改、索引逐筆比對。寫入期間不可中斷；事前必須有 備份_整檔_*（RDB＋RDI 一起還原）。壓縮結果先放硬碟，不吃記憶體"""
import sys,os;ap=sys.argv[1:2]==['apply'];os.environ.update(MENU='1',SEN='1');os.environ.pop('PICK',None)
if __name__=='__main__':sys.argv=['x','t','BOS,NYY,LAD,CHC,SF,ATL,PHI,NYM,SD,SEA,HOU,LAA,BAL,COL,ARZ,CLE,MIL,PIT,DET,TOR,TEX,MIN,STL,CIN,KC','有鏡頭','光線']
from 裝球場 import *;import hashlib
T=H+'/暫存_整排'
def pk(j):
    (n,src),g0=j;t=f'{T}/{n}';b=open(f'{H}/輸出/{src}','rb').read();g=0x20 if g0&0x40 else g0;assert g in(0,0x20),(n,g0);m=hashlib.md5(b).hexdigest()
    if not(os.path.exists(t) and os.path.exists(t+'.md5') and open(t+'.md5').read()==f'{m}{g}'):
        c=zlib.compress(b,6) if g==0x20 else b;hd=bytearray(32);nm=n.encode()[:23];hd[:len(nm)]=nm;struct.pack_into('<II',hd,0x18,len(c),0);s=bytes(hd)+c;open(t,'wb').write(s+b'\0'*(-len(s)%4));open(t+'.md5','w').write(f'{m}{g}')
    return n,os.path.getsize(t),m,len(b),g
def main():
    assert not ap or subprocess.run(['pgrep','-f','s2arm-host'],capture_output=True).returncode==1,'模擬器還開著'
    p,r=D+'/RES00.RDI',D+'/RES10.RDB';size=os.path.getsize(r);d,eo,E=rdi();d=bytearray(d);ix={e[0]:i for i,e in enumerate(E)};miss=[n for n in FILES if n not in ix];print('索引沒有，略過',miss)
    for n in miss:del FILES[n]
    os.makedirs(T,exist_ok=True)
    with ProcessPoolExecutor(3) as ex:PK=list(ex.map(pk,[(x,E[ix[x[0]]][3]) for x in FILES.items()]))
    f=open(r,'rb');S=segs(E,f);assert all(s[3] for s in S);j=json.load(open(H+'/../libs/stamp_slot.json'));a=(j['sector']-rdblib.RES10_SECTOR_BASE)*0x200 if j['sector']>=rdblib.RES10_SECTOR_BASE else j['sector']*0x200;st=(a,a+j['size'],'stamp',True,0,0)
    K=sorted([s for s in S if s[2] not in FILES]+[st]);HO=[[-(-x//0x200)*0x200,y] for x,y in holes(K,size)];print('可用MB',round(sum(y-x for x,y in HO)/1e6),'最大',sorted((round((y-x)/1e6) for x,y in HO),reverse=True)[:10],'要放MB',round(sum(x[1] for x in PK)/1e6),'檔',len(PK))
    W=[]
    for n,s_,m,u,g in sorted(PK,key=lambda t:-t[1]):
        L=-(-s_//0x200)*0x200;h=min((h for h in HO if h[1]-h[0]>=L),key=lambda h:h[1]-h[0],default=None);assert h,('空位不夠',n,L);W.append((n,h[0],L,m));struct.pack_into('<IIB',d,eo+9*ix[n],rdblib.RES10_SECTOR_BASE+h[0]//0x200,(u+3)&~3,g);h[0]+=L
    print('排得下，剩餘最大空位MB',max(round((y-x)/1e6) for x,y in HO))
    if not ap:return print('只試算')
    bk=H+'/備份_'+time.strftime('%m%d_%H%M%S');os.makedirs(bk);shutil.copy2(p,bk);keep=[e for e in E if e[0] not in FILES]
    with open(r,'r+b') as w:
        for n,o,L,m in W:
            sb=bytearray(open(f'{T}/{n}','rb').read());struct.pack_into('<I',sb,0x1c,o//0x200);e=bytes(crypt(bytes(sb),rdblib.RDI_KEY^rdblib.generate_key(n)));w.seek(o);w.write(e+b'\0'*(L-len(e)))
        w.flush();os.fsync(w.fileno())
    f.close();f=open(r,'rb');open(p+'.tmp','wb').write(bytes(crypt(bytes(d),rdblib.RDI_KEY)));os.replace(p+'.tmp',p);dd,_,E2=rdi();assert [e for e in E2 if e[0] not in FILES]==keep,'其他檔案的索引變了'
    for n,o,L,m in W:
        b=read(dd,E2,f,n);assert hashlib.md5(b[:]).hexdigest()==m,n
    S2=segs(E2,f);assert all(s[3] for s in S2);S2=sorted(S2+[st]);ov=[(x[2],y[2]) for x,y in zip(S2,S2[1:]) if y[0]<x[1] and y[0]!=x[0]];assert os.path.getsize(r)==size;print('回讀全部一致；其他索引未變；重疊',ov[:5],'檔案大小',size,'開頭次方值',shift())
if __name__=='__main__':main()
