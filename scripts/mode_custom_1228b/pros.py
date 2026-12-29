"""選秀真人新秀：讀 data_2026/選秀新秀_{美職,中職}_gemini.csv（＋長相檔），做成名冊名字與 524 位元組覆蓋資料"""
import csv,os,re,struct,unicodedata,hashlib
import farm as F
BC,M,A,AP=F.BC,F.M,F.A,F.AP
rd=lambda n:list(csv.DictReader(open(F.D26+n,encoding='utf-8-sig')))
SKIP={'Genei Sato'} # 日籍，不放進美職選秀
jit=lambda n,k,a:int(hashlib.md5((n+k).encode()).hexdigest()[:6],16)%(2*a+1)-a
TY={'SP':(1,0),'RP':(1,1),'C':(2,0),'1B':(3,0),'2B':(4,0),'3B':(5,0),'SS':(6,0),'LF':(7,0),'CF':(7,0),'RF':(7,0)}
#          打 力 跑 臂 守 接（球探 20-80 預設）
DEF={'C':(45,45,35,55,50,55),'1B':(50,55,35,45,45,50),'2B':(50,42,52,48,52,52),'3B':(48,52,45,55,50,50),'SS':(50,45,55,55,55,55),'LF':(50,50,50,47,47,48),'CF':(50,44,60,52,55,53),'RF':(48,53,50,56,50,50)}
def rank(r):
  m=re.search(r'第(\d+)輪',r['排名或順位']);q=re.search(r'第(\d+)順位',r['排名或順位'])
  if m:return (int(m[1])-1)*6+min(int(q[1]) if q else 6,6)
  if '熱門' in r['排名或順位'] or 'U18' in r['排名或順位'] or 'U23' in r['排名或順位']:return 12
  if '潛力' in r['排名或順位']:return 40
  m=re.search(r'(\d+)$',r['排名或順位']);return int(m[1]) if m else 90
def load(cn):
  R=[r for r in rd('選秀新秀_%s_gemini.csv'%('中職' if cn else '美職')) if r['姓名'] not in SKIP]
  p=F.D26+'選秀新秀_美職長相_gemini.csv'
  L={r['姓名']:r for r in rd('選秀新秀_美職長相_gemini.csv')} if not cn and os.path.exists(p) else {}
  for r in R:
    f=L.get(r['姓名'],{})
    for k in('膚色','髮型','髮色','鬍子'):r[k]=r[k] or f.get(k,'')
    r['出生年月日']=r['出生年月日'] or f.get('生日','')
    y=int(re.search(r'\d{4}',r['選秀年'])[0]) if re.search(r'\d{4}',r['選秀年']) else 2027;r['y']=y;r['k']=rank(r)
  # 2026 梯次先出，再 2025，最後 2027；同梯次依排名
  have=set()
  for r in F.people():have.add(F.key(r['姓名']) or r['姓名'])
  for r in rd2():have.add(F.key(r) or r)
  R=[r for r in R if (F.key(r['姓名']) or r['姓名']) not in have]
  R.sort(key=lambda r:({2026:0,2025:1}.get(r['y'],2),r['k']));return R
def rd2():return [r['player_name'].strip() for r in F.rd('appearances_v2_2026.csv')]
def rec(r,cn,base):
  x=bytearray([base])*524;n=r['姓名'];pos=r['守備位置'];P=pos in('SP','RP');b=max(-3,round(5-r['k']/14))
  g=lambda k,d:int(re.search(r'\d+',r[k])[0]) if re.search(r'\d+',r[k] or '') else d
  tb={'右':'R','左':'L','兩':'S'};t=re.match(r'(.)投(.)打',r['投打']);t=tb[t[1]]+tb[t[2]] if t else 'RR'
  if P:
    v=[8,8,20,25,20,20];vel=g('最快球速kmh',(143 if cn else 152)+jit(n,'v',2));co=g('控球',50+jit(n,'c',4));st=g('體力',80 if pos=='SP' else 50)
    BC.set_batter_stats(x,0,*v);BC.set_pitcher_stats(x,vel-(1 if cn else 2),round(22+co*.55+b),round(st*.8+b))
    a=F.arsenal('、'.join('(%s)%s'%(c[:2],c[2:]) for c in r['球種'].split('/') if len(c)>2) if r['球種'] else ['(SL)3、(CH)2','(SL)3、(CU)2','(CU)3、(CH)2','(SL)2、(FS)3'][(jit(n,'p',7)+7)%4])
    A.set_pitch_arsenal(x,[(s,p,max(0,min(5,l))) for s,p,l in a])
  else:
    d=DEF[pos];v=[g(k,d[i]+jit(n,k,4)) for i,k in enumerate(('打擊','力量','跑力','臂力','守備','接球'))]
    if not r['接球'] and r['守備']:v[5]=v[4]
    v=[max(20,min(88,round(16+q*.7+(b if i<2 else b/2)))) for i,q in enumerate(v)]
    BC.set_batter_stats(x,1 if v[1]<42 else 2 if v[1]<56 else 3,*v);BC.set_pitcher_stats(x,120,1,1);A.set_pitch_arsenal(x,[])
  M.set_position(x,pos)
  y=re.match(r'(\d{4})',r['出生年月日'] or '');y=int(y[1]) if y else r['y']-(18 if 'HS' in r['學校'] or '高中' in r['學校'] else 21)
  x[0x128]=y-1900
  hc={'黑':0,'深棕':1,'棕':2,'淺棕':3,'金':3,'紅':4}.get(r['髮色'],1)
  sk=({'小麥':3}.get(r['膚色'],0) if cn else F.SK.get(r['膚色'],1));BC.set_handedness(x,t,skin=sk)
  if not cn:
    bd={'短鬚':1,'落腮鬍':10,'山羊鬍':5}.get(r['鬍子'],0)
    x[0x1c0:0x1d4]=AP.pack_face20(hair_style={'短':21,'長':40,'捲':33}.get(r['髮型'],21),hair_color=hc,beard_id=bd,beard_color=hc if bd else 0,brow_color=hc)
  return bytes(x)
def sch(r,cn):   # 經歷：1 高中 2 大學 3 社會人（遊戲代號＋1）
  t=r['學校'];m=re.match(r'\d{4}',r['出生年月日'] or '');a=2026+(r['y']>2026)-int(m[0]) if m else None
  if 'HS' in t.split() or 'High' in t or re.search('高中|高工|商工|中學|高職|農工|工商|家商',t):return 1
  if not cn or re.search('大學|體大|科大|學院',t):return 2
  if '台灣電力' in t or '合作金庫' in t or a and a>22:return 3
  return 1 if a and a<=19 else 2
def pack():
  """回傳 (美職名字, 中職名字, 附加資料)；附加資料從第 7200 筆（268 位元組一筆）開始"""
  U,C=load(0),load(1);N=[];out=bytearray();assert len(U)<256 and len(C)<256
  for g,R in((2,U),(1,C)):
    body=bytearray(256*536);mask=None
    for j,r in enumerate(R):
      a,b=rec(r,g==1,0),rec(r,g==1,255);m=bytes(255&~(p^q) for p,q in zip(a,b))
      mask=m if mask is None else bytes(p|q for p,q in zip(mask,m));body[j*536:j*536+524]=a
    for j,r in enumerate(R):
      a,b=rec(r,g==1,0),rec(r,g==1,255);m=bytes(255&~(p^q) for p,q in zip(a,b));assert m==mask,r['姓名']
      body[j*536:j*536+524]=bytes(p&q for p,q in zip(a,mask));body[j*536+524:j*536+528]=bytes(TY[r['守備位置']]+(int(r['y']>2026),sch(r,g==1)))
    out+=mask+bytes(8)+struct.pack('<i',len(R))+body
    L=[]
    for r in R:
      if g==1:L.append((r['姓名'].split('．')[0],'',r['姓名'].split('．')[0]))
      else:
        q=unicodedata.normalize('NFKD',r['姓名']).encode('ascii','ignore').decode();f,l=F.split(q);L.append((F.disp(f,l),f,l))
    N.append(L);print('美職' if g==2 else '中職',len(R),'遮罩位元組',sum(map(bool,mask)))
  return N[0],N[1],bytes(out)
if __name__=='__main__':
  a,b,c=pack();print(len(c),a[:6],b[:6])
  import collections;print([collections.Counter(sch(r,g) for r in load(g)) for g in(0,1)]);print(collections.Counter(r['守備位置'] for r in load(0)),collections.Counter(r['守備位置'] for r in load(1)))
