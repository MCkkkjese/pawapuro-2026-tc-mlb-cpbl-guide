import ctypes,sys,json
l=ctypes.CDLL(None);pid=int(sys.argv[1]);m=(ctypes.c_int*3)(1,49,pid);n=ctypes.c_size_t(1<<20);b=ctypes.create_string_buffer(1<<20)
assert l.sysctl(m,3,b,ctypes.byref(n),None,0)==0
r=b.raw[4:n.value];argc=int.from_bytes(b.raw[:4],'little')
p=r.split(b'\0');i=1
while not p[i]:i+=1
a=p[i:i+argc];e={}
for x in p[i+argc:]:
  if b'=' in x:k,v=x.split(b'=',1);e[k.decode()]=v.decode()
json.dump({'argv':[x.decode() for x in a],'exe':p[0].decode(),'env':e},open('launch.json','w'),ensure_ascii=False,indent=0)
for k in sorted(e):
  if k.startswith(('S2A','NX','DM')):print(k,'=',e[k][:150])
