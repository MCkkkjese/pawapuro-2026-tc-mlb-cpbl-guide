#!/usr/bin/env python3
"""把 合格譯文.json（＋規則譯文.json）寫進主程式的文字區。預設試跑；apply 才寫入（要先關模擬器、會備份）。
只在原字串的位元組範圍內改寫，不足補 0，不動長度以外任何位元組。"""
import json,os,sys,shutil,time,hashlib,subprocess
H=os.path.dirname(os.path.abspath(__file__));W="/Volumes/威中Mac/實況野球2026/拆包遊戲/pawapuro2026/work/"
M="/Volumes/威中Mac/本地switch/games/2026-2027/image/mac/main.patched.bin"
new={**json.load(open(H+"/規則譯文.json")),**json.load(open(H+"/合格譯文.json")),**json.load(open(H+"/後修.json"))}
b0=open(M,"rb").read();b=bytearray(b0);S=json.load(open(W+"rodata_jp_all.json"));lo,_,n=S["info"]["ro"][1],0,S["info"]["ro"][2];R=[];same=0
for s in S["strings"]:
    t=new.get(s["jp"])
    if t is None:continue
    v,l=s["va"],s["len"];e=t.encode();cur=b0[v:v+l]
    assert len(e)<=l and lo<=v and v+l<=lo+n and b0[v+l]==0,(s,t)
    if not cur.strip(b"\0") or cur==s["jp"].encode() and False:continue
    x=e+b"\0"*(l-len(e))
    if x==cur:same+=1;continue
    b[v:v+l]=x;R.append((v,l))
R.sort();assert all(a+c<=d for (a,c),(d,_) in zip(R,R[1:])),"區段重疊"
p=0
for v,l in R:assert b[p:v]==b0[p:v];p=v+l
assert b[p:]==b0[p:] and len(b)==len(b0)
print("會改",len(R),"處；已相同",same,"；其餘位元組不變；舊 MD5",hashlib.md5(b0).hexdigest(),"新",hashlib.md5(b).hexdigest())
if sys.argv[1:]!=["apply"]:sys.exit("試跑，沒有寫入")
if subprocess.run(["pgrep","-f","s2arm-host"],capture_output=True).returncode==0:sys.exit("模擬器還開著")
k=M+f".bak_before_text_{int(time.time())}";shutil.copy2(M,k);open(M+".tmp","wb").write(b);shutil.copymode(M,M+".tmp");os.replace(M+".tmp",M)
assert open(M,"rb").read()==bytes(b);print("寫入並讀回一致；備份",k)
