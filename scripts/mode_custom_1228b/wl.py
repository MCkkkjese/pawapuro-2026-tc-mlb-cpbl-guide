import sys;sys.path[:0]=['.','t30']
import st,struct,mem,abbr
S,T,X,x=st.load();pool=mem.rd(S,1363*0x1278);pid={struct.unpack_from('<I',pool,i*0x1278+0xc54)[0]:i for i in range(1363)}
tm=mem.rd(S+0x6254e8,16*0x7a98);mp=mem.rd(S+0xef840c,17);wh=x[39:69];m=x[st.OFF['m']:st.OFF['m']+7200]
for t in range(30):
  w=wh[t];tt=tm[mp[w]*0x7a98:][:0x7a98] if w<0x80 else x[st.OFF['ex']+(w&15)*st.EX:][:0x7a98]
  sw=sl=0;big=[]
  for r in range(70):
    k=struct.unpack_from('<I',tt,0xc+r*12)[0]
    if k and k in pid:
      q=pool[pid[k]*0x1278:(pid[k]+1)*0x1278];sw+=q[0x1dc];sl+=q[0x1dd]
      if q[0x1dc]+q[0x1dd]>9:big.append((q[:14].split(b'\0')[0][-9:].decode('utf8','replace'),q[0x1dc],q[0x1dd],q[0x1df]))
  W=sum(m[(p*900+t*30+c)*4] for p in(0,1) for c in range(30));L=sum(m[(p*900+t*30+c)*4+1] for p in(0,1) for c in range(30))
  print(abbr.N[struct.unpack_from('<I',tt,4)[0]][0],'外' if w&0x80 else '場','隊',W,L,'投手合計',sw,sl,big)
