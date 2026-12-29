import sys;sys.path[:0]=['t30','.']
import st,mem,struct,re
S,T,X,x=st.load();tm=mem.rd(S+0x6254e8,16*0x7a98)
for s in range(3):
  t=tm[s*0x7a98:][:0x7a98];r=[(hex(m.start()),m.group().decode('utf8','replace')) for m in re.finditer(rb'(?:[\xe3-\xe9][\x80-\xbf]{2}|[A-Za-z]){1,}',t[0x340:]) if len(m.group())>=2];print(s,struct.unpack_from('<BBBBI',t),r[:30])
