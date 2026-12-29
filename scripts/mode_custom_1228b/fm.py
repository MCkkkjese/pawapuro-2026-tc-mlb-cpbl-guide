import mem,sys
W=[w.encode(e) for w in sys.argv[1:] for e in('utf8','utf-16-le')];b=mem.b();n=0
for a,z,p in mem.regs():
  if not p&1 or z>0x40000000:continue
  for o in range(0,z,1<<24):
    try:d=mem.rd(a+o,min((1<<24)+64,z-o))
    except Exception:break
    for w in W:
      i=d.find(w)
      if i>=0 and n<9:print(hex(a+o+i),hex(a+o+i-b),d[max(0,i-60):i+60]);n+=1
