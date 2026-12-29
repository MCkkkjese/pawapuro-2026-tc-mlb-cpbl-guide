import pu,sys,re
key=open('anim.bin','rb').read()[:200]
names=[n for n in pu.N if n.endswith('.CHK') and re.match('PEN|SEASON|COMMON',n)]
print(len(names),len(pu.N))
for n in names:
  try:
    v,s,f=pu.info(n)
    if s>6e7 or v<pu.R.RES10_SECTOR_BASE and False:continue
    b=pu.body(n)
  except Exception as e:continue
  k=b.find(key[8:200])
  if k>=0:print(n,k-8,len(b),flush=True)
