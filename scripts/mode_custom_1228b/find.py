import mem,numpy as np
from numpy.lib.stride_tricks import as_strided
R=[r for r in mem.regs() if r[2]&3==3 and 0x7000000000<=r[0]<0x7900000000]
# 合併相鄰
M=[]
for a,z,p in R:
  if M and M[-1][0]+M[-1][1]==a:M[-1][1]+=z
  else:M.append([a,z])
print([(hex(a),z>>20) for a,z in M if z>1<<20])
F=[]
for a,z in M:
  if z<8<<20:continue
  for o in range(0,z,64<<20):
    n=min(z-o,(64<<20)+0x90000);b=np.frombuffer(mem.rd(a+o,n),np.uint8)
    m=n-0x7a98*12
    if m<=0:continue
    ok=(b[:m]>0)&(b[:m]<=12)
    for k in range(1,12):ok&=(b[0x7a98*k:0x7a98*k+m]>0)&(b[0x7a98*k:0x7a98*k+m]<=12)&(b[0x7a98*k:0x7a98*k+m]!=b[:m])
    for i in np.nonzero(ok)[0]:
      v=[int(b[i+0x7a98*k]) for k in range(12)]
      if len(set(v))==12:F.append((a+o+int(i),v))
for x,v in F[:20]:print(hex(x),hex(x-0x6254e8),v)
