import mem,struct
b=mem.b()
n=0
for a,z,p in mem.regs():
  if p&3!=3 or z>1<<31:continue
  for o in range(0,z,1<<24):
    try:d=mem.rd(a+o,min((1<<24)+0x400,z-o))
    except Exception as e:break
    i=-1
    while (i:=d.find(b'Kremer\0',i+1))>=0 and i<1<<24:
      if len(d)<i+0x200:continue
      for base in(84,168,0):
        j=i-base
        if j<0:continue
        t=struct.unpack_from('<4H',d,j+0x118)
        if t[1] in(1506,100,0) and 0<t[0]<65535 and t[2]<400:
          print(hex(a+o+j),base,t,d[j+0x10c:j+0x110].hex());n+=1
print(n)
