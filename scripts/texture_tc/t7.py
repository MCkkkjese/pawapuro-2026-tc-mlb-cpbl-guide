import json,re,pickle,collections,difflib,unicodedata
H='../翻譯重做/';D={**json.load(open(H+'規則譯文.json')),**json.load(open(H+'合格譯文.json')),**json.load(open(H+'後修.json'))}
N=lambda s:unicodedata.normalize('NFKC',s).replace(' ','').replace('　','').replace('－','ー')
DN={}
for k,v in D.items():DN.setdefault(N(k),v)
V={r[9]:r for r in pickle.load(open('uni.pkl','rb'))};J=re.compile('[ぁ-んァ-ヶ一-龥]')
SKIP=re.compile(r'^(RSB|PEN_BG_|CMP_BG_|ATL_BG|ORG_AUD|SCBDTEX|SCOREBOARD|HSIM_BGBASE|SCSMAPMDL|LEG_WBC_BOOK|UTL_FACE)')
T=collections.Counter();im=set();W=collections.defaultdict(set)
for k in range(4):
    for l in open(f'ocr{k}.jsonl'):
        d=json.loads(l);m=d['f'][4:-4]
        if SKIP.match(V[m][0]):continue
        for t in d['t']:
            if t[1]>=.3 and len(J.findall(t[0]))>=2:T[N(t[0])]+=1;im.add(m);W[N(t[0])].add(V[m][0])
if __name__!="__main__":T={}
h=[t for t in T if t in DN]
print([(t,DN[t]) for t in h[:60]])
cs=[t for t in T if any(x.startswith('CSN') for x in W[t])];print('CSN',len(cs),sum(t in DN for t in cs),[t for t in cs if t not in DN][:60])
