import mem,time,sys
B=mem.b();K=[x.encode() for x in sys.argv[1:]];t=time.time();n=0
R=mem.regs();print([(hex(a),hex(z),p) for a,z,p in R if z>1<<28][:12])
for a,z,p in R:
  if z>1<<36:continue
  o=0
  while o<z and n<40 and time.time()-t<95:
    c=min(1<<24,z-o)
    try:d=mem.rd(a+o,c)
    except Exception as e:print('斷',e);sys.exit()
    for k in K:
      i=d.find(k)
      while i>=0 and n<40:print(hex(a+o+i),hex(a+o+i-B),d[max(0,i-12):i+36].replace(b'\0',b'|').decode(errors='replace'));n+=1;i=d.find(k,i+1)
    o+=c-64 if c==1<<24 else c
print('秒',round(time.time()-t))
