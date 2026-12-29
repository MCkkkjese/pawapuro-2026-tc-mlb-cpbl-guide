import sys;P=sys.argv[1:];sys.argv=['x'];from refs import *;import json,re,struct,bisect
R='/Volumes/威中Mac/實況野球2026/'
S=json.load(open(R+'翻譯重做/合格譯文.json'));T=json.load(open(R+'pawapuro-2026-tc-mlb-cpbl-guide/translations/translations_zhtw.json'));D={**T,**{k:v for k,v in S.items() if isinstance(v,str)}}
H=[]
for a,v in D.items():
    if isinstance(v,str) and any(re.search(p,a) for p in P):
        for q in{v,a}:
            e=q.encode();i=b.find(e)
            while i>=0:
                j=b.rfind(b'\0',0,i)+1
                if i-j<200 and (i==j) and b[i+len(e)]==0:H.append((i,a))
                i=b.find(e,i+1)
H=sorted(set(H));A=[h[0] for h in H];lo,hi=min(A),max(A)+1;X={}
for pc_,t in adr(lo,hi,6):
    X.setdefault(t,[]).append(pc_)
for i,a in H:
    pt=[hex(m.start()) for m in re.finditer(re.escape(struct.pack('<Q',i)),b[0x5000000:0x5a00000])] if 0 else []
    print(hex(i),a.replace('\n','/')[:60],[hex(x) for x in X.get(i,[])][:8])
