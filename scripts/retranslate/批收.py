#!/usr/bin/env python3
"""一次收多個 Gemini 對話（browser_batch 輸出檔）。用法：批收.py <txt/json>；每段存成 已翻/gem_<首編號>.tsv，並抽樣對照原文"""
import json,re,sys,os,random,glob
H=os.path.dirname(os.path.abspath(__file__));src={}
for f in glob.glob(H+'/上傳/P*.txt'):
    for l in open(f).read().split('===資料===\n')[-1].split('\n'):
        a=l.split('\t')
        if len(a)==3:src[int(a[0])]=a
for p in sys.argv[1:]:
    for o in json.load(open(p)):
        t=o.get('text','')
        if 'NOT DONE' in t[:200]:print(t[:260].replace('\\n','/'));continue
        if '.....' not in t:continue
        s=json.JSONDecoder().raw_decode(t[t.index('"'):])[0];d={}
        for ln in s.split('\n'):
            m=re.match(r'^(\d+)\t(.*)$',ln)
            if m and m[2].strip():d[int(m[1])]=m[2]
        k=sorted(d);miss=[i for i in range(k[0],k[-1]+1) if i not in d]
        open(f'{H}/已翻/gem_{k[0]:05d}.tsv','w').writelines(f'{i}\t{d[i]}\n' for i in k)
        print('==',k[0],k[-1],len(k),'行 缺',len(miss),miss[:12])
        for i in sorted(random.sample(k,12)):print(i,src[i][2],'→',d[i])
