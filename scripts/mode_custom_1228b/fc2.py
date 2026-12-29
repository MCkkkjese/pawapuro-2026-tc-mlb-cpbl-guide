import pu,sys,re
key=open("anim.bin","rb").read()[92:188]
names=[n for n in pu.N if n.endswith('.CHK') and re.match('HSIM|PEN|SEASON|COMMON|SEN|TEAM|UTL|BTL[A-Z]|SCBD|PBF|L_|MENU',n)]
print(len(names),len(pu.N))
for n in names:
  try:
    v,s,f=pu.info(n)
    if s>6e7 or v<pu.R.RES10_SECTOR_BASE and False:continue
    b=pu.body(n)
  except Exception as e:continue
  k=b.find(key)
  if k>=0:print(n,k-8,len(b),flush=True)
