"""切鏡比原廠.py 三份跑完後：選每段最好的 → $Z/fix_final.pkl"""
import sys;src=open('切鏡比原廠.py').read().split("W={x[0]")[0];sys.argv=['x','0/3'];exec(src)
T={}
for p in glob.glob(Z+'/cmpA_?.pkl'):
    W,Q=pickle.load(open(p,'rb'))
    for q,d in W.items():
        for t,v in d.items():T.setdefault(q,{}).setdefault(t,0);T[q][t]+=v
R={};cnt={}
for x in Q:
    q=x[0];d=T[q];pr={'現':0.,'新':.04,'原':-.005,'原高':.06};t=min(d,key=lambda t:d[t]+pr[t]);cnt[t]=cnt.get(t,0)+1
    if d[t]>.12 or t in('新','原高') or t=='原' and d['現']-d['原']>.03:print(q,{a:round(b,2) for a,b in d.items()},'→',t)
    if t!='現':
        for y in x:R[y]=var(q)[t]
print(cnt);pickle.dump(R,open(Z+'/fix_final.pkl','wb'))
