import sys;sys.path[:0]=['t30','.']
import st,mem,struct
S,T,X,x=st.load();R={0xfb:'LAD',0xfc:'NYY',0xfd:'BOS',0xfe:'HOU',0xff:'SD',0x100:'NYM',0x101:'PHI',0x102:'ATL',0x103:'BAL',0x104:'CHC',0x105:'TEX',0x112:'SEA',0x113:'TOR',0x114:'CLE',0x115:'MIL',0x116:'ARI',0x117:'MIN',0x118:'KC',0x119:'DET',0x11a:'SF',0x11b:'TB',0x11c:'CIN',0x11d:'STL',0x11e:'PIT',0x11f:'LAA',0x120:'MIA',0x121:'WSH',0x122:'OAK',0x123:'COL',0x124:'CHW'}
pool=mem.rd(S,1363*0x1278);P={}
for i in range(1363):
  e=pool[i*0x1278:][:0x1278];p=struct.unpack_from('<I',e,0xc54)[0]
  if p:P[p]=e
tm=[mem.rd(S+0x6254e8+i*0x7a98,0x7a98) for i in range(16)]+[x[st.OFF['ex']+j*st.EX:][:0x7a98] for j in range(14)]
use=set();o=[]
for i,t in enumerate(tm):
  r=[struct.unpack_from('<I',t,0xc+k*12)[0] for k in range(70)];r=[p for p in r if p];new=[p for p in r if p in P and not(100000<=p<100970)]
  dup=[p for p in r if p in use];use|=set(r)
  sp=sum(1 for p in r if p in P and struct.unpack_from('<Q',P[p],0x12c)[0]>>60==1)
  o.append(f"{R[struct.unpack_from('<I',t,4)[0]]}{'' if i<16 else '*'} {len(r)}(投{sp}) 新{len(new)}{' 失'+str(sum(p not in P for p in r)) if any(p not in P for p in r) else ''}{' 重'+str(len(dup)) if dup else ''}")
print('日',struct.unpack('<H',mem.rd(S+0x69ff18,2))[0],'年',struct.unpack('<I',mem.rd(S+0x69ff08,4))[0],'池',len(P),'無隊',len(set(P)-use));print('; '.join(o))
