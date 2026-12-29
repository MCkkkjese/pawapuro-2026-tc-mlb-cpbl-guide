# 用法: python3 改2.py  (stdin: 編號|新譯文，自動找到所在檔案)
import sys,glob,re,subprocess
d={}
for l in sys.stdin:
    l=l.rstrip("\n")
    if "|" in l:
        a,b=l.split("|",1); d[a]=b
for f in glob.glob("已翻/*.tsv"):
    s=open(f,encoding="utf8").read().split("\n"); ch=False
    for i,l in enumerate(s):
        k=l.split("\t",1)[0]
        if k in d and "\t" in l: s[i]=k+"\t"+d[k]; ch=True
    if ch: open(f,"w",encoding="utf8").write("\n".join(s))
subprocess.run(["python3","重翻工具.py","check"])
