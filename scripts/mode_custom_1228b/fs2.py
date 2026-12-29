import mem,re,time,sys
t=time.time();B=mem.b()
q=[x.encode(e) for x in sys.argv[1:] for e in('utf8','utf-16le','utf-32le')]
for a,z,p in mem.regs():
  if z<0x1000 or z>0x40000000 or not p&2 or time.time()-t>50:continue
  for o in range(0,z,1<<24):
    try:d=mem.rd(a+o,min((1<<24)+32,z-o))
    except Exception:break
    for k in q:
      for m in list(re.finditer(re.escape(k),d))[:6]:print(hex(a+o+m.start()-B),q.index(k),repr(d[max(0,m.start()-12):m.start()+24]))
print(round(time.time()-t))
