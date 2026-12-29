import sea
s,D,G=sea.info()
for d in range(278,310):
  r=[('%x'%int.from_bytes(G[q][:4].tobytes(),'little'),*[int(x) for x in G[q][4:8]]) for k,q in enumerate(D[d]) if k and 0<=q<2500 and k<9]
  if r:print(d,r)
