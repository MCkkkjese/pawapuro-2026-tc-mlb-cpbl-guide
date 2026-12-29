"""python farm.py <cdvdroot> [apply]
1. 二軍球員加在 SEN_SCS.CHK 尾端（第 1080 筆起，編號 61000 起）；原有 1080 筆只改大聯盟／中職的年資。
2. 大聯盟 870 人年資＝2026−官方初登場年＋1；中職沒有官方初登場資料，用年齡推估（22 歲入行）。
寫進 RES10 空位，不動檔尾；RES00.RDI 先備份。"""
import sys,os,re,json,csv,struct,zlib,shutil,unicodedata,collections
B='/Volumes/威中Mac/實況野球2026';sys.path[:0]=[B+'/TheShow球場',B+'/libs']
import 空位 as K
from 空位 import rdblib,crypt
import build_cpbl_mod as BC,build_mlb_module as M,apply_2026_csv_rosters as A,apply_appearances_2026 as AP
D26=B+'/data_2026/';BASE=61000
tx=lambda b:bytes(b).split(b'\0')[0].decode('utf8','replace')
key=lambda x:re.sub(r"[^a-z]","",unicodedata.normalize("NFD",x).encode("ascii","ignore").decode().lower())
CP={'樂天桃猿':3034,'富邦悍將':3001,'統一7-ELEVEn獅':3003,'中信兄弟':3026,'味全龍':3004,'台鋼雄鷹':3012}
MB=dict(AZ=1504,ATL=3014,HOU=3017,CLE=1511,PIT=1530,TB=1516,KC=1523,TOR=1514,MIL=1501,BAL=3069,DET=1528,TEX=8500,MIN=1506,BOS=3112,LAA=1532,LAD=3025,COL=1540,NYM=3145,NYY=3007,SD=3059,STL=1518,SF=1521,CHC=3104,CWS=1542,WSH=1536,SEA=1508,PHI=3016,CIN=1524,ATH=1538,MIA=1535)
UN={v:k for k,v in {**CP,**MB}.items()}
rd=lambda n:list(csv.DictReader(open(D26+n,encoding='utf-8-sig')))
PE=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/people.json')) if os.path.exists(os.path.dirname(os.path.abspath(__file__))+'/people.json') else json.load(open(D26+'mlb_people_2026.json'))
def split(n):
  w=n.split(" ")
  if len(w)==1:return "",n
  k=len(w)-1
  if w[-1] in("Jr.","Sr.","II","III","IV"):k-=1
  while k>1 and w[k-1] in("De","La","Los","Del","Van","Von","St.","Santa"):k-=1
  return " ".join(w[:k])," ".join(w[k:])
disp=lambda g,l:l if not g else g+l if re.fullmatch(r"([A-Z]\.)+",g) else f"{g[0]}.{l}"
def debut(name,by):
  c=[p for p in PE.get(key(name),[]) if abs(int(p[0][:4])-by)<=1]
  if not c:return None
  y=min((int(p[1][:4]) for p in c if p[1]),default=2026);return max(1,min(25,2026-y+1))
SLOT={'SL':(0x154,5),'ST':(0x154,6),'SV':(0x154,7),'CU':(0x156,8),'CS':(0x156,8),'KC':(0x156,11),'KN':(0x156,28),'CH':(0x158,18),'FS':(0x158,14),'FO':(0x158,14),'SC':(0x158,18),'SI':(0x15A,23),'FT':(0x15A,23),'FC':(0x160,2)}
def arsenal(s):
  o={}
  for p in re.split('、',re.sub(r'\[\d+\]\s*','',s)):
    m=re.search(r'\((\w+)\)\s*(\d)?',p)
    if not m or m[1] not in SLOT:continue
    sl,pid=SLOT[m[1]];lv=min(6,max(1,int(m[2] or 2)))
    if sl in o:
      if 0x162 not in o and o[sl][0]!=pid and sl!=0x160:o[0x162]=(pid,lv)
    else:o[sl]=(pid,0 if sl==0x160 else lv)
  return [(k,)+v for k,v in o.items()] or [(0x154,5,2)]
SK={'黃':0,'白':1,'小麥':3,'拉丁棕':3,'黑':2}
def people():
  G=list(csv.reader(open(D26+'二軍能力值_gemini.csv')))[1:];L=rd('二軍缺漏清單.csv');o=[]
  for g,r in zip(G,L):
    assert g[0]==r['編號'] and g[1]==r['姓名'],(g[:2],r['姓名'])
    o.append(dict(r,出生=g[2],身高=g[3],彈=g[4],能=g[5:11],投=g[11:14],球=g[14],投打=g[17] or r['投打'],守備位置=g[16] or r['守備位置'],補=0))
  for r in rd('二軍補人_gemini.csv'):
    v=[r[k] for k in('打擊','力量','跑力','臂力','守備','接球')]
    o.append(dict(r,彈=r['彈道'],能=v,投=[r['球速'],r['控球'],r['體力']],球=r['球種'],補=1))
  seen=set();q=[]
  for r in o:
    m=re.search(r'\((\w+)\)',r['球隊']);r['隊']=m[1] if m else r['球隊'];r['u']=MB.get(r['隊']) or CP[r['隊']]
    if (r['u'],r['姓名']) in seen:continue
    seen.add((r['u'],r['姓名']));r['P']=bool(re.search(r'\(P\)|投手',r['守備位置']));q.append(r)
  return q
def order(L):
  """每隊排序：前 11 人（30 隊模式只取這些）要有投有打、守位不缺，其餘接後面"""
  val=lambda r:(int(r['投'][0])-120)*1.6+int(r['投'][1])+.35*int(r['投'][2]) if r['P'] else sum(map(int,r['能']))
  P_=sorted((r for r in L if r['P']),key=val,reverse=True);F=sorted((r for r in L if not r['P']),key=val,reverse=True);f=[]
  pc=lambda r:M.POS_CODE.get(re.search(r'\((\w+)\)',r['守備位置'])[1],7)
  for c in(2,6,7,4,5,3):
    x=next((r for r in F if pc(r)==c),None)
    if x and len(f)<5:f.append(x)
  f+=[r for r in F if r not in f][:max(0,5-len(f))]
  h=f+P_[:11-len(f)];return h+[r for r in F+P_ if r not in h]
RM=None
def roman(cp,disp,last):
  """球衣背面英文字母（12 格，A=1…Z=26、'.'=27）"""
  global RM
  if cp:
    if RM is None:
      RM={},{};
      for r in rd('appearances_v2_2026.csv'):
        n,e=r['player_name'].strip(),r['en_name'].split()
        if not n[:1]>'\u3000' or not e:continue
        U=[w for w in e if w.isupper() and len(w)>1] or e[-1:];L=[w for w in e if w not in U];su=''.join(U)
        chin=e[0] in U and len(U)==1;RM[0][n]=('.'.join(w[0] for w in L)+'.' if chin else '')+su
        if chin and len(n)==3:RM[1].setdefault(n[0],su)
    t=RM[0].get(disp) or RM[1].get(disp[0]) or ''
    if len(t)>12:t=t.split('.')[-1]
  else:
    t=unicodedata.normalize('NFKD',last).encode('ascii','ignore').decode();t=re.sub(r"\s+(Jr\.?|Sr\.?|II|III|IV)$",'',t)
    if len(re.sub('[^A-Za-z]','',t))>12:t=t.split('-')[-1].split()[-1]
  b=bytes(27 if c=='.' else ord(c.upper())-64 for c in t if c.isalpha() and c.isascii() or c=='.')[:12];return b
def names():
  """選秀名冊用的英文、中文姓名各 2,400 個：由現役球員的名與姓重新配對，不與真實球員同名"""
  import random
  R=random.Random(2026);PJ=[r['姓名'] for r in people()]+[r['player_name'] for r in rd('appearances_v2_2026.csv')]
  EN=[unicodedata.normalize('NFKD',n).encode('ascii','ignore').decode() for n in PJ if n[:1]<'\u3000'];real={key(n) for n in EN}
  FL=[split(re.sub(r'\s+(Jr\.|Sr\.|II|III|IV)$','',n)) for n in EN];F=sorted({f for f,_ in FL if f.isalpha() and 2<len(f)<9});L=sorted({l for _,l in FL if l.isalpha() and 2<len(l)<10})
  en=[];seen=set(real)
  while len(en)<2700:
    f,l=R.choice(F),R.choice(L)
    if key(f+l) in seen:continue
    seen.add(key(f+l));en.append((f[0]+'.'+l,f,l))
  roman(1,'王','');CN=[n for n in PJ if len(n)==3 and n[0] in RM[1] and n[:1]>'\u3000'];S=[n[0] for n in CN];G=sorted({n[1:] for n in CN})
  A,B_=sorted({g[0] for g in G}),sorted({g[1] for g in G});cn=[];seen=set(PJ)
  while len(cn)<2700:
    g=R.choice(G) if R.random()<.35 else R.choice(A)+R.choice(B_);n=R.choice(S)+g
    if n in seen or g[0]==g[1]:continue
    seen.add(n);cn.append((n,'',n))
  return en,cn
def draft(b):
  """SEN_DRFT.CHK：第 0～2399 筆原版不動，後面接英文 2,400 筆、中文 2,400 筆（主程式依聯盟選用）"""
  import pros
  h=bytearray(b[:32]);q=struct.unpack_from('<I',b,24)[0];t=b[q:];out=bytearray(b[32:32+2400*268]);o=bytes(out);en,cn=names();ru,rc,ext=pros.pack()
  for k,(L,real) in enumerate(((en,ru),(cn,rc))):
    have={x[0] for x in real};L=real+[x for x in L if x[0] not in have][:2400-len(real)];L+=en[-(2400-len(L)):] if len(L)<2400 else []
    assert len(L)==2400
    for i,(d,f,l) in enumerate(L):
      r=bytearray(o[i*268:i*268+268]);r[:252]=BC.encode_name(d,{})+BC.encode_name(f,{})+BC.encode_name(l,{});r[252:264]=roman(k,d,l).ljust(12,b'\0');out+=r
  assert len(ext)%268==0;out+=ext;z=h+out+t;D_=len(out)-(q-32)
  for x in(12,24,28):struct.pack_into('<I',z,x,struct.unpack_from('<I',b,x)[0]+D_)
  assert len(z)==struct.unpack_from('<I',z,12)[0],(len(z),struct.unpack_from('<I',z,12));return bytes(z)
def mode(R,a,b):return collections.Counter(bytes(r[a:b]) for r in R).most_common(1)[0][0]
def build(files):
  scs=bytearray(files['SEN_SCS.CHK']);k0=(len(scs)-32)//524
  if k0>1080:
    e=32+k0*524;scs=scs[:32+1080*524]+scs[e:]
    for q in(12,24,28):struct.pack_into('<I',scs,q,struct.unpack_from('<I',scs,q)[0]-(k0-1080)*524)
    files=dict(files);files['SEN_SCS.CHK']=bytes(scs)
  assert (len(scs)-32)//524==1080
  T=collections.defaultdict(list);C=collections.Counter()
  new={}
  for N,b in files.items():
    b=bytearray(b)
    for i in range((len(b)-32)//524):
      o=32+i*524;r=b[o:o+524];t=struct.unpack_from('<H',r,0x11a)[0]
      if t in MB.values() and re.search('[\u3040-\u9fff]',tx(r[:84])+tx(r[84:168])+tx(r[168:252])):
        struct.pack_into('<H',b,o+0x11a,0);C['虛構角色移出大聯盟']+=1;continue
      if t not in UN or not (r[0] or r[168]):continue
      zz=roman(t in CP.values(),tx(r[:84]),tx(r[168:252]))
      if zz:b[o+0xfc:o+0x108]=zz.ljust(12,b'\0');C['背面字母']+=1
      if not r[0]:continue
      if struct.unpack_from('<I',r,0x10c)[0]>=30720:T[t].append(bytes(r)) if re.match('[A-Z]',tx(r[84:168])) or t in CP.values() else 0
      full=tx(r[84:168])+' '+tx(r[168:252])
      if t in CP.values():y=max(1,126-r[0x128]-21);C['中職年資']+=1
      elif re.match('[A-Z]',full):y=debut(full,1900+r[0x128]);assert y,full;C['大聯盟年資']+=1
      else:continue
      v=struct.unpack_from('<I',r,0x124)[0];struct.pack_into('<I',b,o+0x124,v&~0x7f|y)
    new[N]=b
  isP=lambda r:int.from_bytes(r[0x12e:0x137],'little')>>44&15==1
  app={(r['team_abbr'].strip(),key(n) or n.strip()):r for r in rd('appearances_v2_2026.csv')+rd('二軍長相_gemini.csv') for n in(r['player_name'],r['en_name']) if n.strip()}
  g=collections.defaultdict(list)
  have={(key(tx(r[84:168])+tx(r[168:252])) or tx(r[:84]),r[0x128]) for v in T.values() for r in v};dupe=[]
  for r in people():
    k=key(r['姓名']) or r['姓名'];by=int(r['出生'][:4])-1900
    if any((k,by+d) in have for d in(-1,0,1)):dupe.append((r['隊'],r['姓名']));continue
    g[r['u']].append(r)
  print('已在一軍，略過',dupe)
  allP=[r for v in T.values() for r in v if isP(r)];allB=[r for v in T.values() for r in v if not isP(r)]
  AB={p:mode(allP if p else allB,0x1e0,0x20c) for p in(1,0)};out=bytearray();n=0;noface=[];info=[]
  for u in sorted(g):
    cp=u in CP.values()
    for r in order(g[u]):
      p=r['P'];c=[x for x in T[u] if isP(x)==p];x=bytearray(c[n%len(c)]);nm=r['姓名'].strip()
      if cp:x[0:252]=BC.encode_name(nm,{})+BC.encode_name('',{})+BC.encode_name(nm,{})
      else:
        a=unicodedata.normalize('NFKD',nm).encode('ascii','ignore').decode();q,l=split(a);x[0:252]=BC.encode_name(disp(q,l),{})+BC.encode_name(q,{})+BC.encode_name(l,{})
      pid=BASE+n;idx=1080+n;x[0x109:0x10c]=pid.to_bytes(3,'little');struct.pack_into('<I',x,0x10c,pid);struct.pack_into('<I',x,0x114,pid<<12|idx)
      no=re.search(r'\d+',r['背號'] or '');no=int(no[0]) if no else 90+n%10
      struct.pack_into('<H',x,0x118,no if no>99 and 0 else (no%1000)|len(str(no))<<12)
      struct.pack_into('<H',x,0x11a,u);x[0x11f]=0
      by=int(r['出生'][:4]);y=(max(1,2026-by-21) if cp else debut(nm,by) or 1);v=struct.unpack_from('<I',x,0x124)[0];struct.pack_into('<I',x,0x124,v&~0x1ff|0x100|y)
      x[0xfc:0x108]=roman(cp,tx(x[:84]),tx(x[168:252])).ljust(12,b'\0');x[0x128]=by-1900;x[0x129:0x12c]=b'\0\0\0'
      f=app.get((r['隊'],key(nm) or nm)) or app.get(({'ATH':'OAK','CWS':'CHW'}.get(r['隊']),key(nm)))
      if not f:f=next((w for (t_,k_),w in app.items() if k_==(key(nm) or nm) and not cp),None)
      if f:
        d,_=AP.normalize_asian_appearance(f);sk=d.pop('skin_code');face=AP.pack_face20(**d)
      else:
        noface.append(nm);sk=SK.get(r.get('膚色',''),1);hc={'黑':0,'深棕':1,'棕':2,'淺棕':3}.get(r.get('髮色',''),1);bd={'短鬚':1,'落腮鬍':10,'山羊鬍':5}.get(r.get('鬍子',''),0)
        face=AP.pack_face20(hair_style={'短':21,'長':40,'捲':33}.get(r.get('髮型',''),21),hair_color=hc,beard_id=bd,beard_color=hc if bd else 0,brow_color=hc)
      x[0x1c0:0x1d4]=face;x[0x1d4:0x1e0]=struct.pack('<II',0xffffffff,0x3fff|struct.unpack_from('<I',x,0x1d8)[0]&0x3fc000|1023<<22)+b'\xff'*4
      x[0x1e0:0x20c]=AB[int(p)]
      BC.set_handedness(x,A.parse_tb(r['投打']),skin=sk)
      A.set_pitch_arsenal(x,arsenal(r['球']) if p else [])
      z=[int(k) for k in r['能']];BC.set_batter_stats(x,int(r['彈'])-1,*[max(1,k) for k in z])
      if p:BC.set_pitcher_stats(x,int(r['投'][0]),max(30,int(r['投'][1])),max(25,int(r['投'][2])))
      else:BC.set_pitcher_stats(x,120,1,1)
      s=r['投手定位'];role=('CP' if 'CP' in s else 'SP' if 'SP' in s else 'RP') if p else re.search(r'\((\w+)\)',r['守備位置'])[1]
      M.set_position(x,role);out+=x;n+=1;info.append((UN[u],tx(x[:84]),role,y))
  scs=new['SEN_SCS.CHK'];h=scs[:32];S=32+(1080+n)*524;old=struct.unpack_from('<I',h,12)[0];tail=scs[32+1080*524:]
  assert len(scs)==old==32+1080*524+len(tail),(len(scs),old,len(tail))
  z=bytearray(scs[:32+1080*524])+out;ds=n*524
  z+=tail;struct.pack_into('<3I',z,12,struct.unpack_from('<I',z,12)[0]+ds,*[0,0]) if 0 else None
  for q in(12,24,28):struct.pack_into('<I',z,q,struct.unpack_from('<I',z,q)[0]+ds)
  new['SEN_SCS.CHK']=z
  print(C,'二軍',n,collections.Counter(i[0] for i in info).most_common(3),'無臉資料',noface);build.info=info
  return {k:bytes(v) for k,v in new.items()}
def main(D):
  K.D=D;p,r=D+'/RES00.RDI',D+'/RES10.RDB';d,eo,E=K.rdi(p);d=bytearray(d);f=open(r,'rb');size=os.path.getsize(r);W=[]
  def rdf(e):
    k=rdblib.RDI_KEY^rdblib.generate_key(e[0]);f.seek((e[1]-rdblib.RES10_SECTOR_BASE)*512);h=bytes(crypt(f.read(32),k));c=struct.unpack_from('<I',h,24)[0];f.seek((e[1]-rdblib.RES10_SECTOR_BASE)*512);t=32+c;t+=-t%4;return h,zlib.decompress(bytes(crypt(f.read(t),k))[32:32+c])
  S=K.segs(E,f);assert all(s[3] for s in S);j=json.load(open(B+'/libs/stamp_slot.json'));q=j['sector'];q=(q-rdblib.RES10_SECTOR_BASE if q>=rdblib.RES10_SECTOR_BASE else q)*512;S.append((q,q+j['size'],'stamp',True,0,0))
  NN=('SEN_SCS.CHK','SEN_OB.CHK','SEN_JPN.CHK','SEN_DRFT.CHK');I={N:next((i,e) for i,e in enumerate(E) if e[0]==N) for N in NN};old={N:rdf(I[N][1]) for N in NN};new=build({N:old[N][1] for N in NN[:3]});new[NN[3]]=draft(old[NN[3]][1])
  for N in NN:
    b=new[N];h=old[N][0]
    if b==old[N][1]:continue
    z=zlib.compress(b,6);s=bytearray(h);struct.pack_into('<I',s,24,len(z));s+=z;s+=b'\0'*(-len(s)%4);L_=-(-len(s)//512)*512;S.sort()
    H=[(-(-x//512)*512,y) for x,y in K.holes(S,size)];a=min((h_ for h_ in H if h_[1]-h_[0]>=L_ and h_[0]>=1<<20),key=lambda q:q[1]-q[0]);cur=a[0];S.append((cur,cur+L_,N,True,0,0))
    struct.pack_into('<I',s,28,cur//512);enc=bytes(crypt(bytes(s),rdblib.RDI_KEY^rdblib.generate_key(N)));W.append((cur,enc+b'\0'*(L_-len(enc))));struct.pack_into('<IIB',d,eo+9*I[N][0],rdblib.RES10_SECTOR_BASE+cur//512,(len(b)+3)&~3,32);print(N,len(old[N][1]),'→',len(b),'空位',hex(cur),L_)
  if 'apply' in sys.argv and W:
    shutil.copy2(p,p+'.bak_before_farm')
    with open(r,'r+b') as w:
      for cur,enc in W:w.seek(cur);w.write(enc)
      w.flush();os.fsync(w.fileno())
    open(p+'.tmp','wb').write(bytes(crypt(bytes(d),rdblib.RDI_KEY)));os.replace(p+'.tmp',p)
    _,_,E2=K.rdi(p);assert [x for x in E2 if x[0] not in NN]==[x for x in E if x[0] not in NN]
    for N in NN:assert rdf(E2[I[N][0]])[1]==new[N]
    assert os.path.getsize(r)==size and K.shift(r)==9;print('已寫入、回讀一致')
if __name__=='__main__':main(sys.argv[1])
