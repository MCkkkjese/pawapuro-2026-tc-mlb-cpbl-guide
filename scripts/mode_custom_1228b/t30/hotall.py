import sys;sys.path[:0]=['t30','.']
import build30,mem
r,pl,sz=build30.build();b=mem.b()
for a,c in r:
  if a==0x1effa10:continue
  mem.code(b+a,c)
print('套用',len(r));import json;json.dump(pl,open('t30/pl.json','w'))
