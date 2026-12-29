#!/usr/bin/env python3
"""stdin 每行 編號|新譯文，改寫 已翻/<檔名>.tsv 裡的那幾行，再跑檢查。用法：改.py <檔名>"""
import sys,os,subprocess
H=os.path.dirname(os.path.abspath(__file__));f=f"{H}/已翻/{sys.argv[1]}.tsv"
n=dict(l.split("|",1) for l in sys.stdin.read().split("\n") if l)
L=[l.rstrip("\n").split("\t") for l in open(f)];assert set(n)<={a for a,_ in L},set(n)-{a for a,_ in L}
open(f,"w").writelines(f"{a}\t{n.get(a,b)}\n" for a,b in L)
print(subprocess.run([sys.executable,H+"/重翻工具.py","check"],capture_output=True,text=True).stdout,open(H+"/待翻/補翻.tsv").read())
