"""統一字塊：cells[md5]=[(x0,y0,x1,y1,日文,信心,來源)]"""
import json,pickle,re,collections
from work import items,N,J,K,V,B
O=pickle.load(open('seg.pkl','rb'));T={}
for k in range(6):
    for l in open(f'socr{k}.jsonl'):
        d=json.loads(l);T[d['f'][4:-4]]=d['t']
C={}
for r,ts in items():
    if r[0].startswith('FES_BOOK_NAME'):continue
    m=r[9];c=[]
    for x0,y0,x1,y1,k in O.get(m,[]):
        t=T.get(k,[])
        t=[q for q in t if q[1]>=.3]
        if len(t)==1 and J.search(t[0][0]):c.append((x0,y0,x1,y1,N(t[0][0]),t[0][1],'塊'))
    for i,x in ts:       # 沒被詞塊蓋到的 OCR 框
        ax=(x[4]-x[2])*(x[5]-x[3])
        cov=sum(max(0,min(q[2],x[4])-max(q[0],x[2]))*max(0,min(q[3],x[5])-max(q[1],x[3])) for q in c)
        if ax>0 and cov<.35*ax and len(J.findall(x[0]))>=1:c.append((x[2],x[3],x[4],x[5],N(x[0]),x[1],'框'))
    if c:C[m]=c
pickle.dump(C,open('cells.pkl','wb'))
if __name__=='__main__':
    U=collections.Counter();F=collections.defaultdict(set);cf={}
    for m,c in C.items():
        for q in c:U[q[4]]+=1;F[q[4]].add(re.sub(r'\d+','#',V[m][0][:-4]));cf[q[4]]=max(cf.get(q[4],0),q[5])
    ka=[t for t in U if K.search(t)];kj=[t for t in U if not K.search(t)]
    print(len(C),sum(map(len,C.values())),'不同',len(U),'含假名',len(ka),'純漢字',len(kj),'假名信心≥.5',sum(cf[t]>=.5 for t in ka))
    json.dump({t:[U[t],cf[t],sorted(F[t])] for t in U},open('cells_u.json','w'),ensure_ascii=False)
