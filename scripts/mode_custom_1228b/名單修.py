"""python 名單修.py <cdvdroot> [apply]
1. 大聯盟 870 人補 2026 年齡（+0x128 出生年−1900；原本在球季裡全部變成 18 歲，會讓季賽全員暴力成長、沒人退休）。年齡來自官方成績檔；中職沒有資料的一律 27 歲。
2. 大谷翔平捕手適性 6 → 0（原本被當成捕手）。
寫進 RES10 的空位，不動檔尾；RES00.RDI 先備份。"""
import sys,os,re,json
B='/Volumes/威中Mac/實況野球2026'
sys.path[:0]=[B+'/TheShow球場',B+'/libs']
import 空位 as K,struct,zlib,shutil,unicodedata,collections
from 空位 import rdblib,crypt
key=lambda x:re.sub(r"[^a-z]","",unicodedata.normalize("NFD",x).encode("ascii","ignore").decode().lower())
txt=lambda b:bytes(b).split(b'\0')[0].decode('utf8','replace')
AGE={}
for y in('_2025','') :
  for f in('hitting','pitching'):
    for x in json.load(open(f'{B}/data_2026/mlb_stats_2026/{f}{y}.json'))["stats"][0]["splits"]:
      a=x['stat'].get('age')
      if a:AGE[key(x['player']['fullName'])]=a+(1 if y else 0)
AGE.setdefault('joejimenez',31)
CP={3001,3003,3004,3012,3026,3034};C=collections.Counter()
MAN={}
def patch(n,b):
  b=bytearray(b)
  for i in range((len(b)-32)//524):
    o=32+i*524;r=b[o:o+524];t=struct.unpack_from('<H',r,0x11a)[0]
    if not r[0] or not(t==8500 or 3000<t<4000 or 1500<t<1600):continue
    full=txt(r[84:168])+' '+txt(r[168:252]);mlb=t not in CP
    if mlb and re.match('[A-Z]',full):
      a=AGE.get(key(full))
      if a is None:a=27;MAN[full]=t
      C['大聯盟']+=1
    elif t in CP and r[0x128]==108:a=27;C['中職']+=1
    else:continue
    b[o+0x128]=126-min(max(a,18),45)
    if struct.unpack_from('<I',r,0x10c)[0]>=55000:v=struct.unpack_from('<I',b,o+0x14c)[0];struct.pack_into('<I',b,o+0x14c,v&~(0xff<<18)|126<<18);C['參考年2026']+=1  # 借用歷代名將格子（編號 55000 起）：參考年＝2026，主程式 patch_age 看到就不平移年齡
    if full=='Shohei Ohtani':v=int.from_bytes(r[0x134:0x137],'little');assert v>>3&7 in(0,6);b[o+0x134:o+0x137]=(v&~(7<<3)).to_bytes(3,'little');C['大谷']+=1
  return bytes(b)
def main(D):
  K.D=D;p,r=D+'/RES00.RDI',D+'/RES10.RDB';d,eo,E=K.rdi(p);d=bytearray(d);f=open(r,'rb');size=os.path.getsize(r);W=[];new={}
  def rd(e):
    k=rdblib.RDI_KEY^rdblib.generate_key(e[0]);f.seek((e[1]-rdblib.RES10_SECTOR_BASE)*512);h=bytes(crypt(f.read(32),k));c=struct.unpack_from('<I',h,24)[0];f.seek((e[1]-rdblib.RES10_SECTOR_BASE)*512);t=32+c;t+=-t%4;return h,zlib.decompress(bytes(crypt(f.read(t),k))[32:32+c])
  S=K.segs(E,f);assert all(s[3] for s in S);j=json.load(open(B+'/libs/stamp_slot.json'));q=j['sector'];q=(q-rdblib.RES10_SECTOR_BASE if q>=rdblib.RES10_SECTOR_BASE else q)*512;S.append((q,q+j['size'],'stamp',True,0,0))
  for N in('SEN_SCS.CHK','SEN_OB.CHK','SEN_JPN.CHK'):
    i,e=next((i,e) for i,e in enumerate(E) if e[0]==N);h,o=rd(e);b=patch(N,o);assert len(b)==len(o)
    if b==o:continue
    z=zlib.compress(b,6);s=bytearray(h);struct.pack_into('<I',s,24,len(z));s+=z;s+=b'\0'*(-len(s)%4);L_=-(-len(s)//512)*512;S.sort()
    H=[(-(-x//512)*512,y) for x,y in K.holes(S,size)];a=min((h for h in H if h[1]-h[0]>=L_ and h[0]>=1<<20),key=lambda h:h[1]-h[0]);cur=a[0];S.append((cur,cur+L_,N,True,0,0))
    struct.pack_into('<I',s,28,cur//512);enc=bytes(crypt(bytes(s),rdblib.RDI_KEY^rdblib.generate_key(N)));W.append((cur,enc+b'\0'*(L_-len(enc))));struct.pack_into('<IIB',d,eo+9*i,rdblib.RES10_SECTOR_BASE+cur//512,(len(b)+3)&~3,32);new[N]=(i,b)
    print(N,'空位',hex(cur),'長',L_)
  print(C,'查無年齡（用 27）',MAN)
  if 'apply' in sys.argv and W:
    shutil.copy2(p,p+'.bak_before_ages')
    with open(r,'r+b') as w:
      for cur,enc in W:w.seek(cur);w.write(enc)
      w.flush();os.fsync(w.fileno())
    open(p+'.tmp','wb').write(bytes(crypt(bytes(d),rdblib.RDI_KEY)));os.replace(p+'.tmp',p)
    _,_,E2=K.rdi(p);assert [x for x in E2 if x[0] not in new]==[x for x in E if x[0] not in new]
    for N,(i,b) in new.items():assert rd(E2[i])[1]==b
    assert os.path.getsize(r)==size and K.shift(r)==9;print('已寫入、回讀一致')
if __name__=='__main__':main(sys.argv[1])
