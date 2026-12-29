import json,pickle,re
V={r[9]:r for r in pickle.load(open('uni.pkl','rb'))};B={}
for k in range(4):
    for l in open(f'ocr{k}.jsonl'):
        d=json.loads(l);m=d['f'][4:-4];h=V[m][3];s=max(1,min(3,round(96/h+.3))) if h<96 else 1
        B[m]=[(t[0],t[1],*[v/s for v in t[2:6]],t[6]/s) for t in d['t']]
