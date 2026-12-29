# 全部 49 種組合：同聯盟場次相同、主客平衡、無撞日、二軍有排、季後賽齊全
import gen,struct
from collections import Counter
g=gen.Gen();bad=0
for a in range(2,9):
  for b in range(2,9):
    I=list(range(1,17));D,G=g.run(I[:a],I[a:a+b]);s=gen.summ(D,G,a,b)
    IL=Counter();H=Counter();FM=Counter();PR=Counter();last=0;cs=366;C=Counter()
    for d in range(366):
      for x in D[d,1:]:
        if x<0:continue
        f=int.from_bytes(G[x][:4].tobytes(),'little');h,w=int(G[x][4]),int(G[x][5]);C[f]+=1
        if f==64:cs=min(cs,d)
        if f==16:IL[h]+=1;IL[w]+=1;H[h]+=1;last=d
        if f==8:PR[min(h,w),max(h,w)]+=1;H[h]+=1;last=d
        if f==2048:FM[h]+=1;FM[w]+=1
    T=I[:a+b];tot=[s['reg'].get(t,0)+IL[t] for t in T];A,B=tot[:a],tot[a:]
    hb=max(abs(H[t]*2-tot[i]) for i,t in enumerate(T))
    p=[C[k] for k in(0x20,0x40,0x80,0x100,0x200,0x400)]
    ok=len(set(A))==1 and len(set(B))==1 and not s['dbl'] and not s['dup'] and p==[2,3,3,6,6,7] and min(FM[t] for t in T)>0 and hb<=6 and last<cs and s['ngame']<=2500
    bad+=not ok
    print(a,b,'場次',A[0],B[0],'交流',IL[1],IL[a+1],'主客差',hb,'最後一天',last,'二軍',sorted(set(FM[t] for t in T)),'總',s['ngame'],'' if ok else '★',p if not ok else '',s['dbl'])
print('不合格',bad)
