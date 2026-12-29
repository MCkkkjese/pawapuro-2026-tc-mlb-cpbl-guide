import sys;sys.path[:0]=['t30','.']
import st,mem,struct
S,T,X,x=st.load();o=st.OFF;wh=x[39:69]
tm=mem.rd(S+0x6254e8,16*0x7a98);mp=mem.rd(S+0xef840c,17);pool=mem.rd(S,1363*0x1278)
pid={struct.unpack_from('<I',pool,i*0x1278+0xc54)[0]:i for i in range(1363)}
print('日',struct.unpack('<H',mem.rd(S+0x69ff18,2))[0],'page',x[4])
for tag in range(30):
  w=wh[tag];t=tm[mp[w]*0x7a98:][:0x7a98] if w<0x80 else x[o['ex']+(w&15)*st.EX:][:0x7a98]
  A=[];B=[];n=0
  for r in range(70):
    e=t[0xc+r*12:][:12];q=struct.unpack_from('<I',e)[0]
    if q not in pid or not q:continue
    b=pid[q]*0x1278;s,k=struct.unpack_from('<HH',pool,b+0xc58);pit=struct.unpack_from('<Q',pool,b+0x12c)[0]>>60
    if pit==1:A.append((e[4],e[5],e[6],s,k))
  print(tag,'外' if w>=0x80 else '內',len(A),' '.join('%d%d%s:%d/%d'%(a[0],a[1],'r%d'%a[2] if a[2] else '',a[3]//100,a[4]) for a in A[:34]))
