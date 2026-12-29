import pu,re,time,sys
t=time.time();c=[n for n in pu.N if re.search(r'COM|NUM|SYS|SHARE|COMMON',n)]
print(len(c),c[:60])
for n in c:
  v,s,f=pu.info(n)
  if s>40<<20:continue
  if time.time()-t>45:print('停在',n);break
  try:b=pu.body(n)
  except Exception as e:continue
  if b and b'COM_NUMBER_S_01' in b:
    print('有',n,len(b),b.count(b'COM_NUMBER_S_01'))
    for x,o in pu.txlib.locate(b):
      if 'NUMBER' in x['name']:print(x,o)
