import sys;sys.path[:0]=['t30','.']
import st,mem,struct,collections
S,T,X,x=st.load();X30=x[:4]==b'\x30\x33\x4d\x4c'
pool=mem.rd(S,1363*0x1278);P={}
for i in range(1363):
  e=pool[i*0x1278:][:0x1278];p=struct.unpack_from('<I',e,0xc54)[0]
  if p:P[p]=e
tm=[mem.rd(S+0x6254e8+i*0x7a98,0x7a98) for i in range(16)]+([x[st.OFF['ex']+j*st.EX:][:0x7a98] for j in range(14)] if X30 else [])
seen=collections.Counter();yr=collections.Counter();age=collections.Counter()
print('30隊',X30,'池',len(P))
for i,t in enumerate(tm):
  if not t[4]and not t[5]:continue
  ids=[(struct.unpack_from('<I',t,0xc+k*12)[0],t[0x10+k*12],t[0x11+k*12],k) for k in range(70)];ids=[q for q in ids if q[0]]
  for q in ids:seen[q[0]]+=1
  L2=[P[q[0]] for q in ids if q[0] in P and struct.unpack_from('<I',P[q[0]],0x124)[0]>>7&3==2]
  nm=lambda e:e[:84].split(b'\0')[0].decode('utf8','replace')
  if len(sys.argv)<2 or i<3 or i==20:print(i,hex(struct.unpack_from('<I',t,4)[0]),'人',len(ids),'一軍',len(ids)-len(L2),'二軍',len(L2),[(nm(e),e[0x128]+1900,e[0x124]&127,struct.unpack_from('<H',e,0x118)[0]&0xfff) for e in L2[:3]],'缺',sum(q[0] not in P for q in ids),'旗',collections.Counter((q[1],q[2]) for q in ids))
for e in P.values():yr[e[0x124]&127]+=1;age[126-e[0x128]]+=1
print('重複',[k for k,v in seen.items() if v>1][:5],'年資',sorted(yr.items()),'年齡',sorted(age.items()))
for e in P.values():
  n=e[:84].split(b'\0')[0].decode('utf8','replace')
  if n in('M.Trout','A.Judge','J.Verlander','P.Skenes','S.Ohtani','J.Altuve'):print(n,'年資',e[0x124]&127,'年齡',126-e[0x128])
