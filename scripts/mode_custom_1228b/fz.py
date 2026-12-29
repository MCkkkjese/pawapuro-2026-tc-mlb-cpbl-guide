import sys,mem
K=[w.encode() for w in sys.argv[1:]]
R=[r for r in mem.regs() if r[2]&3==3 and 0x7000000000<=r[0]<0x7900000000]
M=[]
for a,z,p in R:
  if M and M[-1][0]+M[-1][1]==a:M[-1][1]+=z
  else:M.append([a,z])
for a,z in M:
  for o in range(0,z,32<<20):
    n=min(z-o,(32<<20)+64);b=mem.rd(a+o,n)
    for k in K:
      i=b.find(k)
      while i>=0:
        print(k.decode(),hex(a+o+i),b[max(0,i-24):i].hex(),b[i:i+24].split(b'\0')[0].decode('utf8','replace'));i=b.find(k,i+1)
