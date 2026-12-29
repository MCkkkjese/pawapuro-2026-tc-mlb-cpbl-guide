import json,re,pickle,collections
V={r[9]:r for r in pickle.load(open('uni.pkl','rb'))}
K=re.compile('[ぁ-んァ-ヶ]');J=re.compile('[一-龥]')
g=collections.Counter();gj=collections.Counter();ex={}
for k in range(4):
    for l in open(f'ocr{k}.jsonl'):
        try:d=json.loads(l)
        except:continue
        r=V[d['f'][4:-4]];s=' '.join(t[0] for t in d['t'] if t[1]>=.4)
        n=re.sub(r'\d+','#',r[0])
        if len(K.findall(s))>=2:g[n]+=1;ex.setdefault(n,[]).append(s[:40])
        elif len(J.findall(s))>=2:gj[n]+=1;ex.setdefault(n+'|漢',[]).append(s[:40])
print(sum(g.values()),sum(gj.values()))
for n,c in g.most_common(150):print(n[:-4],c,'｜'.join(ex[n][:3])[:90])
print('--漢字');print([(n[:-4],c,ex[n+'|漢'][:2]) for n,c in gj.most_common(50)])
