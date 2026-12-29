from xa import *
import numpy as np,collections
W=np.asarray(w,dtype=np.uint32)
# 存取 +0x124（字組）、+0x128（字組），且有 +0x10c 讀取的函式
hit=collections.defaultdict(lambda:collections.defaultdict(list))
for nm,op,off,sh in(('L124',0xb9400000,0x124,2),('L128',0xb9400000,0x128,2),('S124',0xb9000000,0x124,2),('S128',0xb9000000,0x128,2),('LB128',0x39400000,0x128,0),('SB128',0x39000000,0x128,0),('ID',0xb9400000,0x10c,2),('LX128',0xf9400000,0x128,3),('SX128',0xf9000000,0x128,3),('LB124',0x39400000,0x124,0),('LH11a',0x79400000,0x11a,1),('LH124',0x79400000,0x124,1)):
  for i in np.nonzero((W&0xfffffc00)==(op|((off>>sh)<<10)))[0]:
    if (int(W[i])>>5)&31!=31:hit[f(int(i))][nm].append(hex(int(i)*4))
for k,v in hit.items():
  if ('ID' in v) and any(x in v for x in('S124','S128','SB128')) and any(x in v for x in('L124','L128','LB128','LB124')):print(k,{a:b[:4] for a,b in v.items()})
# 函式 0x20afa50 的呼叫者及附近：以 0xb8 表（OB 資料表 3000×0xb8）
