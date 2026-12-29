#!/usr/bin/env python3
"""把瀏覽器讀出的 Gemini 譯文（工具輸出 JSON）拆存到 已翻/gem_<首編號>.tsv。用法：收件.py <json>..."""
import json,re,sys,os
H=os.path.dirname(os.path.abspath(__file__))
for p in sys.argv[1:]:
    t=json.load(open(p))[0]["text"];s=json.JSONDecoder().raw_decode(t[t.index('"'):])[0];d={}
    for ln in s.split("\n"):
        m=re.match(r"^(\d+)\t(.+)$",ln)
        if m:d[int(m[1])]=m[2]
    k=sorted(d);f=f"{H}/已翻/gem_{k[0]:05d}.tsv";open(f,"w").writelines(f"{i}\t{d[i]}\n" for i in k)
    miss=[i for i in range(k[0],k[-1]+1) if i not in d];print(os.path.basename(f),len(k),"行",k[0],"-",k[-1],"缺",len(miss),miss[:10])
