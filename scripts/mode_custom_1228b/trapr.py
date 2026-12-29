import mem,struct
T=int(open('trap.txt').read());print('次數',mem.u64(T))
for i in range(min(32,mem.u64(T))):
  v=struct.unpack('<6Q',mem.rd(T+64+i*64,48));print([hex(x) for x in v])
