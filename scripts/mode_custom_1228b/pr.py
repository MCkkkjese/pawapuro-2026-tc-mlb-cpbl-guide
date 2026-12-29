import sys;sys.path[:0]=['t30','.']
import st,mem,struct
S,T,X,x=st.load();pool=mem.rd(S,1363*0x1278);P={struct.unpack_from('<I',pool,i*0x1278+0xc54)[0]:pool[i*0x1278:][:0x1278] for i in range(1363)}
tm=[(0x100+i,mem.rd(S+0x6254e8+i*0x7a98,0x7a98)) for i in range(16)]+[(j,x[st.OFF['ex']+j*st.EX:][:0x7a98]) for j in range(14)]
for w,t in tm:
  id=struct.unpack_from('<I',t,4)[0];o=[]
  for k in range(70):
    p=struct.unpack_from('<I',t,0xc+k*12)[0];e=P.get(p)
    if e and (e[0x12f]>>4==0 and struct.unpack_from('<Q',e,0x12c)[0]>>60==1 or struct.unpack_from('<Q',e,0x12c)[0]>>60==1):
      r=t[0xc+k*12:][:12];o.append('%d%d%x/%d-%x:%s%d/%d'%(r[4],r[5],r[6],r[7],r[8],{0x10:'先',0x20:'中',0x40:'?'}.get(e[0x137]&0x70,hex(e[0x137]&0x7f)),struct.unpack_from('<H',e,0x43a)[0],struct.unpack_from('<H',e,0x424)[0]//3))
  print(hex(w),hex(id),t[0],' '.join(o))
