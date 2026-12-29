import sys;sys.path[:0]=['.','t30']
import st,mem,struct,pros,time
S,T,X=st.get();b=b''.join(mem.rd(S+o,0x40000) for o in range(0,0xf00000,0x40000));open('S.bin','wb').write(b)
print('隊',struct.unpack_from('<H',b,0x6254e8+4))
for cn in(0,1):
  L=pros.load(cn);h=[]
  for r in L:
    n=r['姓名'].split('．')[0] if cn else pros.F.disp(*pros.F.split(r['姓名']))
    k=b.find(pros.BC.encode_name(n,{}).rstrip(b'\0')+b'\0')
    if k>=0:h.append((hex(k),n,r['守備位置'],r['y']))
  print(cn,len(h),h[:10],h[-4:])
