import sys;sys.path[:0]=['t30','.']
import st,mem,struct,collections
S,T,X,x=st.load();G=mem.rd(S+0x6a2fb8,2500*24);gt=x[st.OFF['gt']:][:5000];d=struct.unpack('<H',mem.rd(S+0x69ff18,2))[0]
g0=struct.unpack_from('<366h',x,st.OFF['g0'])
A='BAL BOS HOU TEX MIN'.split()
H=collections.defaultdict(collections.Counter)
for d2 in range(d,274):
  g=g0[d2]
  if g<0:continue
  for i in range(15):
    q=G[(g+i)*24:][:24];H[gt[(g+i)*2]][q[17]]+=1
st_=x[8:25]
print(d,'page',x[4]);
for t in sorted(H):print(t,dict(H[t]))
print('st',list(st_),'xt',list(x[25:39]))
N='BAL BOS HOU TEX SEA TOR CLE MIN KC DET TB LAA OAK CHW NYY'.split()
import json
nm={}
tm=mem.rd(S+0x6254e8,16*0x7a98);mp=mem.rd(S+0xef840c,17);wh=x[39:69]
R={0xfb:'LAD',0xfc:'NYY',0xfd:'BOS',0xfe:'HOU',0xff:'SD',0x100:'NYM',0x101:'PHI',0x102:'ATL',0x103:'BAL',0x104:'CHC',0x105:'TEX',0x112:'SEA',0x113:'TOR',0x114:'CLE',0x115:'MIL',0x116:'ARI',0x117:'MIN',0x118:'KC',0x119:'DET',0x11a:'SF',0x11b:'TB',0x11c:'CIN',0x11d:'STL',0x11e:'PIT',0x11f:'LAA',0x120:'MIA',0x121:'WSH',0x122:'OAK',0x123:'COL',0x124:'CHW'}
def tn(t):
  w=wh[t];z=tm[mp[w]*0x7a98:][:8] if w<0x80 else x[st.OFF['ex']+(w&15)*st.EX:][:8];return R[struct.unpack_from('<I',z,4)[0]]
nm=[tn(t) for t in range(30)];sl={wh[t] if wh[t]<0x80 else 0x15+(wh[t]&15):nm[t] for t in range(30)}
for d2 in(d-1,d,d+1):
  g=g0[d2];print('日',d2,g)
  if g<0:continue
  for i in range(15):
    q=G[(g+i)*24:][:24];print(i,'gt',nm[gt[(g+i)*2]],nm[gt[(g+i)*2+1]],'列',sl.get(q[4]),sl.get(q[5]),'分',q[6],q[7],'場',q[17],end=' ; ')
  print()
