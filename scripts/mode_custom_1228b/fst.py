import mem,re,time
t=time.time();q=['決賽ステ'.encode(),'ステージ'.encode(),'ステージ'.encode('utf-16le'),'ステージ'.encode('utf-32le'),'ステージ'.encode('shift_jis')]
for a,z,p in mem.regs():
  if z<0x1000 or z>0x30000000 or time.time()-t>45:continue
  for o in range(0,z,1<<24):
    try:d=mem.rd(a+o,min((1<<24)+32,z-o))
    except Exception:break
    for k in q:
      for m in list(re.finditer(re.escape(k),d))[:3]:print(hex(a),hex(a+o+m.start()),q.index(k),repr(d[max(0,m.start()-24):m.start()+30]))
print(time.time()-t)
