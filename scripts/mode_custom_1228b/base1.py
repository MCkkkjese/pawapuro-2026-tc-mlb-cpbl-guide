exec(open('base.py').read())
print(len(E),E[:3],sum(e[2] for e in E)/1e9,flush=True);E.sort(key=lambda e:e[1])
q=['ステージ'.encode(),'投手作為'.encode(),'ステージ'.encode('utf-16le')];t=time.time();er=0
for e in E:
  if e[2]>6e6:continue
  try:b=rd0(e)
  except Exception as x:
    er+=1
    if er<4:print('err',e,x)
    continue
  c=[b.count(k) for k in q]
  if any(c):print(e[0],e[2],c,flush=True)
print('done',time.time()-t,er)
