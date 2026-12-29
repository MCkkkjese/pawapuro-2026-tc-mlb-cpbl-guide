#!/usr/bin/env python3
"""一軍格只有 31 個：名單第 32 人以後會放到二軍格。打序若排到他們，0xa7f570 會寫出 31 bytes 陣列外 → 選 DH 制後閃退。
用法：fix_roster31.py [檔案]   只檢查（重現 0xa87170→0xa88900→0xa7f570 的格號算法）
      fix_roster31.py apply    把越界的先發與前 31 人中最弱、未先發的野手（留一名替補捕手）對調，備份後寫入"""
import sys,os,struct,time,shutil,subprocess
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import fix_lineups_1222 as F
# 名單表, 隊數, 打序表(無DH), 打序表(有DH)
G=[("0xf5 系",0x3e68474,17,0x57278b4,0x5728244),("0x112 系",0x5725e74,15,0x57267d4,0x5727044),("0x121 系",0x3e69dac,4,0x3e68fbc,0x3e6931c)]
def check(m):
    bad=[]
    for nm,ra,n,*tb in G:
        for t in range(n):
            q=struct.unpack_from("<40I",m,ra+t*160)
            slots=[i for i in range(40) if q[i]][:31]                      # a87170：一軍格 → 原始編號
            for d,a in enumerate(tb):
                for v in range(2):
                    for b in range(9):
                        p,pos=struct.unpack_from("<II",m,a+t*144+v*72+8*b)
                        if not p:continue
                        raw=q.index(p) if p in q else 0x46                 # c353d4／c342ec
                        if raw==0x46:bad.append((nm,t,d,v,b,p,"不在名單"));continue
                        x=slots.index(raw) if raw in slots else raw        # a88900：找不到就留原始編號
                        if x>=31:bad.append((nm,t,d,v,b,p,f"寫到 buf+{x}（只有 31）"))
    return bad
def main(ap):
    m=bytearray(open(F.X,"rb").read());bad=check(m);print("現行越界",len(bad));[print(" ",*b) for b in bad]
    T=F.T;dec=bytearray(F.rdblib.crypt_bytes(open(T.MOD_RDI,"rb").read(),F.rdblib.RDI_KEY));fc,eo,n2i=T.parse_rdi_layout(dec);R,_=F.load(dec,eo,n2i)
    ch=[]
    for nm,t,p in sorted({(b[0],b[1],b[5]) for b in bad}):
        _,ra,n,*tb=next(g for g in G if g[0]==nm);a=ra+t*160;q=struct.unpack_from("<40I",m,a)
        use={struct.unpack_from("<I",m,x+t*144+8*i)[0] for x in tb for i in range(18)}
        c=[x for x in q[:31] if x not in use and R[x]["pos"] not in(1,2)]
        w=min(c,key=lambda x:F.bat(R[x])+.5*R[x]["fld"]);i,j=q.index(p),q.index(w)
        print("  替補野手",[(R[x]["n"],round(F.bat(R[x])+.5*R[x]["fld"])) for x in c]);print(f"  對調：{R[p]['n']}(第{i+1}) ↔ {R[w]['n']}(第{j+1})")
        struct.pack_into("<I",m,a+4*i,w);struct.pack_into("<I",m,a+4*j,p);ch.append((a,q))
    after=check(m);print("修正後越界",len(after));assert not after
    for a,q in ch:assert sorted(struct.unpack_from("<40I",m,a))==sorted(q)
    if not ap or not ch:return
    assert subprocess.run(["pgrep","-f","s2arm-host"],capture_output=True).returncode,"模擬器還開著"
    o=open(F.X,"rb").read();df=[i for a,_ in ch for i in range(a,a+160) if o[i]!=m[i]];assert len(o)==len(m)
    b=F.X+f".bak_before_roster31_{int(time.time())}";shutil.copy2(F.X,b)
    with open(F.X,"r+b") as f:
        for a,_ in ch:f.seek(a);f.write(m[a:a+160])
    assert open(F.X,"rb").read()==bytes(m);print("已寫入並讀回一致，改動",len(df),"bytes；備份",b)
if __name__=="__main__":
    if sys.argv[1:] and sys.argv[1]!="apply":
        r=check(open(sys.argv[1],"rb").read());print("越界",len(r));[print(" ",*b) for b in r]
    else:main(sys.argv[1:]==["apply"])
