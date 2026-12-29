# adg.py 旗標(hex) 日 欄：在記憶體補一場
import sys;sys.path[:0]=['.','t30']
import st,mem,struct
S,T,X=st.get();G=mem.rd(S+0x6a2fb8,2500*24)
f,d,j=int(sys.argv[1],16),int(sys.argv[2]),int(sys.argv[3])
i=next(i for i in range(2499,0,-1) if not any(G[i*24:i*24+4]))
mem.wr(S+0x6a2fb8+i*24,struct.pack('<IBB10xBB6x',f,17 if f==0x20 else 0,18 if f==0x20 else 0,1,0x2e))
a=S+0x69ff1a+d*34;print('日旗標',mem.rd(a,34).hex());mem.wr(a+j*2,struct.pack('<H',i))
