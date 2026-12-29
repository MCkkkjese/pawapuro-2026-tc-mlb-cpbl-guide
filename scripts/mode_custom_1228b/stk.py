import re,mem,sys
b=mem.b();L=open('smp.txt',errors='ignore').read().splitlines();h='';seen={}
for l in L:
  if re.search(r'^\s+\d+ Thread_\d+',l):h=l.strip()
  for m in re.finditer(r'\[0x([0-9a-f]+)\]',l):
    a=int(m[1],16)-b
    if 0<a<0x3000000:seen.setdefault(h,[]).append((hex(a),int(re.match(r'[ +!:|]*(\d+)',l).group(1))))
for h,v in seen.items():print(h[:50],len(v),v[:14])
