import sys,time,subprocess,mem
b=mem.b();p=mem.u64(b+0x6727a58)
for k in sys.argv[1:]:
  s=set();q=subprocess.Popen(['./k.sh',k])
  while q.poll() is None:s.add((mem.u32(p+8),mem.u32(p+0x10)))
  print(k,[(hex(x),hex(y)) for x,y in s])
