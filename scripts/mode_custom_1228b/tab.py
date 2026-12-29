import mem,sea
S=sea.S();T=mem.rd(S+0x6b3e64,0x1d10)
ids=[i for i in T[:16] if i];n=len(ids);print('ids',list(T[:16]),'日',int.from_bytes(mem.rd(S+0x69ff18,2),'little'))
for nm,o in(('聯盟',0x1510),('交流',0x1910)):
  print(nm)
  for i in range(n):print('  ',T[i],['%d-%d-%d/%d'%tuple(T[o+i*64+j*4:o+i*64+j*4+4]) for j in range(n)])
R=mem.rd(S+0x6b3ca4,0x1c0)
for q in range(2):
  print('排名',q,[tuple(R[q*0x70+k*14:q*0x70+k*14+8]) for k in range(8) if R[q*0x70+k*14]])
