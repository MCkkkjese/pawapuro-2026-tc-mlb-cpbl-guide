import sys;sys.path[:0]=['t30','.']
import st,mem,struct,collections
S,T,X,x=st.load();o=st.OFF;wh=x[39:69]
tm=mem.rd(S+0x6254e8,16*0x7a98);mp=mem.rd(S+0xef840c,17)
for tag in range(30):
  w=wh[tag];t=tm[mp[w]*0x7a98:][:0x7a98] if w<0x80 else x[o['ex']+(w&15)*st.EX:][:0x7a98]
  c=collections.Counter()
  for r in range(70):
    e=t[0xc+r*12:][:12]
    if struct.unpack_from('<I',e)[0]:c[e[4],e[5]]+=1
  print(tag,'外' if w>=0x80 else '內',sum(c.values()),dict(c),end=' | ' if tag%2==0 else '\n')
