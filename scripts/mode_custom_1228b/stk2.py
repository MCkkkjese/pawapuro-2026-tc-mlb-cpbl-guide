import re,mem,numpy as np,xa
b=mem.b();st=np.asarray(xa.st);h='';D={}
def fn(a):return int(st[np.searchsorted(st,a//4,'right')-1])*4
for l in open('smp.txt',errors='ignore').read().split('Binary Images')[0].splitlines():
  if re.search(r'^\s+\d+ Thread_\d+',l):h=l.strip()[:60]
  m=re.search(r'\[0x([0-9a-f]+)',l);k=re.match(r'[ +!:|]*(\d+) ',l)
  if m and k:
    a=int(m[1],16)-b
    if 0<a<0x2f00000:D.setdefault(h,[]).append((len(k.group(0))-len(k.group(1)),hex(fn(a)),hex(a),int(k[1])))
for h,v in D.items():
  print('##',h,len(v))
  for d,f,a,c in v[:22]:print(' '*(d//2),f,a,c)
