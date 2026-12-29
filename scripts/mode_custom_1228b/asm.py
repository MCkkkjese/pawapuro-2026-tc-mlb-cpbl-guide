import subprocess,re,struct,tempfile,os
def asm(addr,text):
  """組譯；分支／adrp 目標寫成 0x絕對位址"""
  out=['.text','L_s:'];
  for l in text.strip().splitlines():
    l=l.split('//')[0].rstrip()
    for q in l.split(';'):
      q=q.strip()
      if not q:continue
      m=re.match(r'(.*:\s*)?(b|bl|b\.\w+|cbn?z|tbn?z|adr)\s+(.*?)(0x[0-9a-f]+)$',q)
      if m and not(m[2].startswith('tb') and m[3].count(',')<2):q=f'{m[1] or ""}{m[2]} {m[3]}L_s+({m[4]}-{addr:#x})'
      out.append(q)
  d=tempfile.mkdtemp(dir='.');open(d+'/a.s','w').write('\n'.join(out)+'\n')
  r=subprocess.run(['clang','-target','aarch64-linux-gnu','-c',d+'/a.s','-o',d+'/a.o'],capture_output=True,text=True)
  if r.returncode:raise SystemExit(r.stderr+'\n'+'\n'.join(out))
  b=open(d+'/a.o','rb').read();subprocess.run(['rm','-r',d])
  so=struct.unpack('<Q',b[0x28:0x30])[0];n=struct.unpack('<H',b[0x3c:0x3e])[0];sx=struct.unpack('<H',b[0x3e:0x40])[0]
  S=[struct.unpack('<IIQQQQIIQQ',b[so+i*64:so+i*64+64]) for i in range(n)]
  st=S[sx];name=lambda s:b[st[4]+s[0]:].split(b'\0')[0]
  for s in S:
    if s[1] in(4,9) and s[5]:raise SystemExit('有未解析的重定位')
  for s in S:
    if name(s)==b'.text':return b[s[4]:s[4]+s[5]]
