import sys;sys.path[:0]=['.','t30']
import st,mem,struct
S,T,X,x=st.load();tm=mem.rd(S+0x6254e8,16*0x7a98);mp=mem.rd(S+0xef840c,17);bad=0
for tag in range(30):
  w=x[39+tag];t=tm[mp[w]*0x7a98:][:0x7a98] if w<0x80 else x[st.OFF['ex']+(w&15)*st.EX:][:0x7a98]
  d={}
  for i in range(70):
    p=struct.unpack_from('<I',t,0xc+i*12)[0]
    if p:d[p]=t[0xc+i*12+4],t[0xc+i*12+7]
  r=[d.get(p) for p in struct.unpack_from('<6I',t,0x1608) if p]
  c=sum(v[1]==4 for v in d.values());up=sum(v[0]==1 for v in d.values())
  ok=len(r)>=5 and all(v==(1,1) for v in r) and c==1 and up<=31
  if not ok:bad+=1;print(tag,r,'終結者',c,'一軍',up)
print('30 隊輪值檢查，異常',bad)
