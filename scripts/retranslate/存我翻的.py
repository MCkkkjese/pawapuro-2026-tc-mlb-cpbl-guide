#!/usr/bin/env python3
"""我翻的批次：stdin 每 10 行前有一個 @編號 當定位點，逐行對號；行數不符就整批不存。用法：存我翻的.py <檔名>"""
import sys,os
H=os.path.dirname(os.path.abspath(__file__));o=[];n=None
for l in sys.stdin.read().split("\n"):
    if not l:continue
    if l[0]=="@":
        k=int(l[1:]);assert n in(None,k),f"定位點 @{k} 前面行數不對，目前數到 {n}";n=k;continue
    o.append(f"{n}\t{l}\n");n+=1
open(f"{H}/已翻/{sys.argv[1]}.tsv","w").writelines(o);print("存",len(o),"行，到",n-1)
