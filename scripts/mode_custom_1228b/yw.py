# 監看：日期、年度、在場／場外球員的季成績非零人數；有變就記一行
import sys,time;sys.path[:0]=['.','t30']
import st,struct,mem
last=None;t0=time.time()
while time.time()-t0<float(sys.argv[1]):
  try:
    S,T,X,x=st.load()
    if x[:4]!=b'LM30':time.sleep(1);continue
    pool=mem.rd(S,1363*0x1278);tm=mem.rd(S+0x6254e8,16*0x7a98);r=[0,0,0,0]
    pid={struct.unpack_from('<I',pool,i*0x1278+0xc54)[0]:i for i in range(1363)}
    for z,L in((0,[tm[i*0x7a98:] for i in range(16)]),(2,[x[st.OFF['ex']+j*st.EX:] for j in range(14)])):
      for t in L:
        for q in range(70):
          k=struct.unpack_from('<I',t,0xc+q*12)[0]
          if k in pid and k:
            b=pool[pid[k]*0x1278:];r[z]+=1;r[z+1]+=any(b[0x1dc:0x1e0]) or any(b[0x2cc:0x2d0])
    d=(struct.unpack('<H',mem.rd(S+0x69ff18,2))[0],x[4],*r)
  except Exception as e:d=('?',str(e)[:40]);
  if d!=last:print(time.strftime('%X'),d,flush=True);last=d
  time.sleep(.6)
