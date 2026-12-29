import sys;sys.path[:0]=['t30','.']
import st,mem,struct
S,T,X,x=st.load()
pool=mem.rd(S,1363*0x1278);P={}
for i in range(1363):
  e=pool[i*0x1278:][:0x1278];P[struct.unpack_from('<I',e,0xc54)[0]]=e
nm=lambda e:e[:20].split(b'\0')[0].decode('utf8','replace')
for n in('L.Gilbert','H.Birdsong','S.Hentges','J.Taillon'):
  for e in P.values():
    if nm(e)==n:print(n,struct.unpack_from('<20H',e,0x424),'前',struct.unpack_from('<24H',e,0x3f4))
tm=[mem.rd(S+0x6254e8+i*0x7a98,0x7a98) for i in range(16)]+[x[st.OFF['ex']+j*st.EX:][:0x7a98] for j in range(14)]
for t in tm[:3]+tm[8:11]+tm[16:20]:
  o=[]
  for k in range(70):
    p=struct.unpack_from('<I',t,0xc+k*12)[0];e=P.get(p)
    if e:
      v=struct.unpack_from('<20H',e,0x424);g=struct.unpack_from('<H',e,0x43a)[0]
      if g:o.append((g,v[0]//3,nm(e)))
  o.sort(key=lambda q:-q[1]);print(hex(struct.unpack_from('<I',t,4)[0]),[(a,b) for a,b,_ in o])
print('---')
for t in tm[3:6]+tm[16:18]:
  print(hex(struct.unpack_from('<I',t,4)[0]))
  for k in range(70):
    p=struct.unpack_from('<I',t,0xc+k*12)[0];e=P.get(p)
    if e and ((struct.unpack_from('<Q',e,0x12c)[0]>>60)==1 or struct.unpack_from('<H',e,0x43a)[0]):
      print('  ',nm(e),t[0xc+k*12+4:0xc+k*12+12].hex(),'適',hex(e[0x137]&0x7f),'G',struct.unpack_from('<H',e,0x43a)[0],'IP',struct.unpack_from('<H',e,0x424)[0]//3,'體',struct.unpack_from('<H',e,0xc58)[0],end=';')
  print()
