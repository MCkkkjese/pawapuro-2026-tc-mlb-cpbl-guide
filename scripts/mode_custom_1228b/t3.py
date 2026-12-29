import gen,sys,numpy as np
g=gen.Gen();a,b=int(sys.argv[1][0]),int(sys.argv[1][1]);I=list(range(1,17))
D,G=g.run(I[:a],I[a:a+b])
lo,hi=int(sys.argv[2]),int(sys.argv[3])
for d in range(lo,hi):
  print(d,(d-85)%7,'f%x'%(int(D[d,0])&0xffff),' '.join('-' if x<0 else '%d:%x/%d-%d/%s'%(x,int.from_bytes(G[x][:4].tobytes(),'little'),G[x][4],G[x][5],G[x][6:].tobytes().hex()) for x in D[d,1:]) if len(sys.argv)>4 else ' '.join('-' if x<0 else '%x/%d-%d'%(int.from_bytes(G[x][:4].tobytes(),'little'),G[x][4],G[x][5]) for x in D[d,1:]))
