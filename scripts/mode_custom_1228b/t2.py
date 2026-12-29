import gen,sys,time
from collections import Counter
g=gen.Gen();IDS=[1+i for i in range(17)]
T=time.time()
def rep(n1,n2):
  D,G=g.run(IDS[:n1],IDS[n1:n1+n2]);s=gen.summ(D,G,n1,n2);IL=Counter()
  for d in range(366):
    for k in range(16):
      x=int(D[d,1+k])
      if x>=0 and G[x][0]&16:IL[int(G[x][4])]+=1;IL[int(G[x][5])]+=1
  r=[s['reg'].get(t,0) for t in IDS[:n1+n2]];i=[IL[t] for t in IDS[:n1+n2]]
  print(n1,n2,'L',r[:n1],r[n1:],'IL',sorted(set(i)),'farm',s['post'].get(2048),'post',{k:v for k,v in s['post'].items() if k not in(16,2048)},'dbl',s['dbl'],'n',s['ngame'],flush=True)
for p in (sys.argv[1:] or ['66','67','76','77','68','86','78','87','88','55','44','56','65','45','33','22','26','62','28','82','58','48','38','57','11','21','12']):
  rep(int(p[0]),int(p[1]))
print(time.time()-T)
