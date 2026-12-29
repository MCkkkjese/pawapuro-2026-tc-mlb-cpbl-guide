import mem,sea,sys
s=sea.S();N=0x900000;o=bytearray()
for a in range(0,N,1<<20):o+=mem.rd(s+a,min(1<<20,N-a))
open(sys.argv[1],'wb').write(o);print(hex(s))
