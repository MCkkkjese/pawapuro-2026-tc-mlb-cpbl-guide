import sys;sys.path[:0]=['t30','.']
import st,mem,struct
S,T,X,x=st.load();B=mem.rd(S+0x931d8c,0x3598);pool=mem.rd(S,1363*0x1278)
pid={struct.unpack_from('<I',pool,i*0x1278+0xc54)[0]:i for i in range(1363)}
tm=mem.rd(S+0x6254e8,16*0x7a98);mp=mem.rd(S+0xef840c,17);wh=x[39:69]
own={}
for t in range(30):
  w=wh[t];d=tm[mp[w]*0x7a98:][:0x7a98] if w<0x80 else x[st.OFF['ex']+(w&15)*st.EX:][:0x7a98]
  for r in range(70):
    k=struct.unpack_from('<I',d,0xc+r*12)[0]
    if k:own[k]=(t,w if w<0x80 else 0x15+(w&15))
def nm(k):
  b=pool[pid[k]*0x1278:][:0x54].split(b'\0')[0]
  if b[:1]==b'\xfe':b=bytes([x[st.OFF['nm']+pid[k]]])+b[1:]
  return b.decode('utf8','replace')
def bat(k,o):return struct.unpack_from('<H',pool,pid[k]*0x1278+0x44c+2*o)[0]
bad=0
for i in range(69):
  o=4+i*0x188 if i<24 else 0x24c4+(i-24)*0x74 if i<31 else 0x27f0+(i-31)*0x5c
  k=struct.unpack_from('<I',B,o)[0]
  if k not in own:print(i,'—',k,end=' ; ');continue
  ok=B[o+0x59]==own[k][1];bad+=not ok
  print(i,nm(k),'隊',own[k][0],'場外' if own[k][1]>=0x15 else '','' if ok else 'X%d/%d'%(B[o+0x59],own[k][1]),B[o+0x58:o+0x5c].hex()[:2],end=' ; ')
print('\n錯',bad)
for l in(0,1):
  L=[k for k in own if (own[k][0]<15)==(l==0) and k in pid]
  print('聯盟',l,'HR',[(nm(k),bat(k,5)) for k in sorted(L,key=lambda k:-bat(k,5))[:3]],'RBI',[(nm(k),bat(k,6)) for k in sorted(L,key=lambda k:-bat(k,6))[:3]],'SB',[(nm(k),bat(k,8)) for k in sorted(L,key=lambda k:-bat(k,8))[:3]],'AVG',[(nm(k),round(bat(k,2)/bat(k,1),3)) for k in sorted([k for k in L if bat(k,0)>=502],key=lambda k:-bat(k,2)/bat(k,1))[:3]])
for i in list(range(0,6))+list(range(12,18)):
  o=4+i*0x188;k=struct.unpack_from('<I',B,o)[0];print(i,nm(k),B[o-4:o+4].hex(),[bat(k,q) for q in range(24)],B[o+4:o+0x58].hex(),B[o+0x5c:o+0x74].hex())
for n in('N.Kurtz','N.Arenado'):
  for k in own:
    if k in pid and nm(k)==n:print(n,k,[bat(k,q) for q in range(24)])
