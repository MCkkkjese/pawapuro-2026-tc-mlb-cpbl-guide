import sys;sys.path[:0]=['.','t30']
import st,struct,mem
S,T,X,x=st.load();pool=mem.rd(S,1363*0x1278);tm=mem.rd(S+0x6254e8,16*0x7a98)
P={struct.unpack_from('<I',pool,i*0x1278+0xc54)[0]:i for i in range(1363)}
W=x[st.OFF['wh']:st.OFF['wh']+30];N='nyy,bos,hou,bal,tex,sea,tor,cle,min,kc,det,tb,laa,oak,cws,lad,sd,nym,phi,atl,chc,mil,ari,sf,cin,stl,pit,mia,wsh,col'.split(',')
print('日',struct.unpack('<H',mem.rd(S+0x69ff18,2))[0],'年',struct.unpack('<I',mem.rd(S+0x69ff10,4))[0])
o=[];mp=mem.rd(S+0xef840c,17)
for t in range(30):
  w=W[t];b=tm[mp[w]*0x7a98:] if w<0x80 else x[st.OFF['ex']+(w&15)*st.EX:]
  r=[struct.unpack_from('<I',b,0xc+12*q)[0] for q in range(70)];r=[k for k in r if k in P and k]
  a=[pool[P[k]*0x1278:] for k in r]
  o.append(f"{N[t]}{'*' if w<0x80 else ' '} {len(r)}人 勝{sum(p[0x1dc] for p in a if p[0x1dc]<60)} 敗{sum(p[0x1dd] for p in a if p[0x1dd]<60)} 非零{sum(any(p[0x1c8:0x1e0]) for p in a)}/{sum(any(p[0x2cc:0x300]) for p in a)}/{sum(any(p[0x424:0x45c]) for p in a)}")
for i in range(0,30,3):print(' | '.join(o[i:i+3]))
