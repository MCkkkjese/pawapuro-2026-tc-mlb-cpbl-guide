from hand import *
d=json.load(open(R+'/data_2026/mlb_people_2026.json'));O={}
for k,v in d.items():
  for x in v:O.setdefault(key(x[4]),[]).append(x)
import csv
CP={};J='/data_2026/'
for r in csv.DictReader(open(R+J+'rosters_pitches_jerseys_v2_2026.csv',encoding='utf-8-sig')):CP[(r['球員姓名'] if r['聯盟']=='CPBL' else key(r['英文名']))]=r['投打習慣']
C=defaultdict(Counter);bad=[];un=0;rows=[]
for f,i,r in recs():
  g,l=txt(r[0x54:0xa8]),txt(r[0xa8:0xfc]);nb=r[0x11e]&15;t=struct.unpack_from('<H',r,0x11a)[0]
  if re.match('[A-Za-z]',l):
    k=key(g+' '+l);o=O.get(k)
    if o and len({(x[7],x[8]) for x in o})==1:h=o[0][8]+o[0][7];C[h][nb]+=1;rows.append((f,i,t,g+' '+l,nb,h))
    else:un+=1
  else:
    z=CP.get(l+g)
    if z and t in(0xbd2,0xbda,0xbb9,0xbbb,0xbbc,0xbc4,0x822):h={'左':'L','右':'R','雙':'S','兩':'S'};q=re.findall('[左右雙兩]',z);q=h[q[0]]+h[q[1]];C[q][nb]+=1;rows.append((f,i,t,l+g,nb,q))
for h in sorted(C):print(h,C[h].most_common(8))
print('對得到',len(rows),'對不到西方名',un)
M={h:C[h].most_common(1)[0][0] for h in C}
M=dict(LL=5,LR=1,LS=9,RL=4,RR=0,RS=8)
print('不符',[(f[4:-4],i,hex(t),n,nb,h) for f,i,t,n,nb,h in rows if nb!=M.get(h,nb)])
MT=Counter(t for f,i,t,n,nb,h in rows if re.match('[A-Z]',n))
big={t for t,c in MT.items() if c>18};print('大聯盟隊碼',len(big))
um=[]
seen={(f,i) for f,i,*_ in rows}
for f,i,r in recs():
  t=struct.unpack_from('<H',r,0x11a)[0];l=txt(r[0xa8:0xfc]);g=txt(r[0x54:0xa8])
  if t in big and (f,i) not in seen and re.match('[A-Za-z]',l):um.append((f[4:-4],i,hex(t),g+' '+l,r[0x11e]&15))
print('大聯盟隊中對不到',len(um),um[:80])
# 各隊左打比例
W=defaultdict(Counter)
for f,i,t,n,nb,h in rows:
  if t in big:W[t][h[1]]+=1
print({hex(t):dict(c) for t,c in list(W.items())[:34]})
