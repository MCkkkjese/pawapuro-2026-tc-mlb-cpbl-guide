#!/usr/bin/env python3
"""修 (1) 主程式「預設先發打線表」：換名單後各守位的球員沒跟著改 → 第一局防守會突然換人；
   (2) 球員檔 +0x118 的背號：低 12 bit 號碼、高 4 bit 位數（"00"=號碼0+位數2）。
用法：fix_lineups_1222.py        試跑
      fix_lineups_1222.py apply  備份後寫入
打線表每列 9 筆 (u32 球員編號, u32 守位 2..9=C/1B/2B/3B/SS/LF/CF/RF、10=DH、0=空)。"""
import sys,os,struct,time,shutil,subprocess,itertools
from collections import defaultdict,Counter
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import rdblib,apply_tiers_roles_2026 as T
X="/Volumes/威中Mac/本地switch/games/2026-2027/image/mac/main.patched.bin"
CHK=("SEN_SCS.CHK","SEN_OB.CHK","SEN_JPN.CHK")
TEAMS={1501,1504,1506,1508,1511,1514,1516,1518,1521,1523,1524,1528,1530,1532,1535,1536,1538,1540,1542,3034,3001,3003,3026,3004,3012,3025,3007,3112,3017,3059,3145,3016,3014,3069,3104,8500}
TABLE=[(0x57267d4,128),(0x3e68fbc,8),(0x3e6931c,8)]           # (起點, 列數)，每列 72 bytes
ROST=[(0x3e68474,17),(0x3e69dac,4),(0x5725e74,15)]            # 登錄名單，每列 40 個 u32
PN={2:"捕",3:"一",4:"二",5:"三",6:"游",7:"左",8:"中",9:"右",10:"DH"}
def load(dec,eo,n2i):
    R={};B={}
    for c in CHK:
        h,b=T.read_chk_rdb(dec,n2i,eo,c);B[c]=(h,bytearray(b))
        for i in range((len(b)-32)//524):
            r=b[32+i*524:32+(i+1)*524];p=struct.unpack_from("<I",r,0x10C)[0]
            if not p:continue
            x=int.from_bytes(r[0x12E:0x137],"little");R[p]=dict(p=p,n=r[:84].split(b"\0")[0].decode("utf8","replace"),t=struct.unpack_from("<H",r,0x11A)[0],pos=x>>44&15,
                pf=[x>>(48+3*k)&7 for k in range(7)],**dict(zip(("con","pwr","spd","arm","fld","cat"),[x>>(2+7*k)&127 for k in range(6)])))
    return R,B
bat=lambda r:r["con"]+r["pwr"]+.3*r["spd"]
def fit(r,q):
    k=min(q,7);d={2:.5*r["fld"]+.4*r["cat"]+.3*r["arm"],3:.3*r["fld"]+.4*r["cat"],4:.6*r["fld"]+.3*r["spd"]+.2*r["cat"],5:.5*r["fld"]+.4*r["arm"],6:.8*r["fld"]+.4*r["arm"]+.2*r["spd"],7:.4*r["fld"]+.2*r["spd"],8:.7*r["fld"]+.6*r["spd"],9:.4*r["fld"]+.5*r["arm"]}[q]
    pr=r["pf"][k-1]
    return (1000 if r["pos"]==k else pr*60-300 if pr else -5000)+bat(r)+d
def lineup(F):
    oh=[r for r in F if 'Ohtani' in r['n']];F=[r for r in F if r not in oh]   # 大谷只當 DH
    D={0:(0,())}                                   # 守位集合 → (總分, 選人)
    for i,r in enumerate(F):
        N=dict(D)
        for k,(s,c) in D.items():
            for j in range(8):
                if not k>>j&1:
                    v=s+fit(r,j+2);z=k|1<<j
                    if z not in N or N[z][0]<v:N[z]=(v,c+((j+2,i),))
        D=N
    L={q:F[i] for q,i in D[255][1]}
    rest=[r for r in F if r not in L.values()];L[10]=oh[0] if oh else max(rest,key=bat);return L
def order(L,qs):
    S=sorted(qs,key=lambda q:-bat(L[q]));top=S[:6];o=[]
    c=max(top[:4],key=lambda q:L[q]["pwr"]);top.remove(c)                       # 4 棒：前段最有力
    l=max(top,key=lambda q:L[q]["spd"]+.6*L[q]["con"]);top.remove(l)             # 1 棒：快＋巧打
    return [l,top[1],top[0],c,*top[2:],*S[6:]]
def main(ap):
    dec=bytearray(rdblib.crypt_bytes(open(T.MOD_RDI,"rb").read(),rdblib.RDI_KEY));fc,eo,n2i=T.parse_rdi_layout(dec);R,B=load(dec,eo,n2i)
    m0=open(X,"rb").read();m=bytearray(m0);act={}
    for a,n in ROST:
        for k in range(n):
            P=[p for p in struct.unpack_from("<40I",m,a+k*160) if p in R]
            if P:act[Counter(R[p]["t"] for p in P).most_common(1)[0][0]]=P[:31]   # 一軍格只有 31 個，排到第 32 人以後會閃退（見 fix_roster31.py）
    assert TEAMS<=set(act),TEAMS-set(act)
    rows=defaultdict(list);badb=0
    for a,n in TABLE:
        for k in range(n):
            o=a+k*72;P=[struct.unpack_from("<II",m,o+8*i) for i in range(9)];t={R[p]["t"] for p,_ in P if p};assert len(t)==1,(hex(o),t);t=t.pop()
            assert sorted(q for _,q in P) in([0]+list(range(2,10)),list(range(2,11))),hex(o)
            if t in TEAMS:rows[t].append((o,sorted(q for _,q in P)));badb+=sum(1 for p,q in P if 1<q<10 and R[p]["pos"]!=min(q,7))
    miss=0
    for t in sorted(TEAMS):
        assert len(rows[t])==4,(t,len(rows[t]))
        F=[R[p] for p in act[t] if R[p]["pos"]!=1];L=lineup(F)
        for q in range(2,10):
            if L[q]["pos"]!=min(q,7):miss+=1;print("  非主守位",t,L[q]["n"],PN[q],L[q]["pf"])
        for o,qs in rows[t]:
            qq=[q for q in qs if q];od=order(L,qq);assert sorted(od)==qq and len({L[q]["p"] for q in od})==len(od)
            for i in range(9):struct.pack_into("<II",m,o+8*i,*((L[od[i]]["p"],od[i]) if i<len(od) else (0,0)))
        od=order(L,list(range(2,11)));print(t," ".join(f"{PN[q]}{L[q]['n']}" for q in od))
    print("打線表：守位不符",badb,"格 →",miss,"位")
    # ---- 背號位數 ----
    v=rdblib.RdiIndex();n=0;zero=[]
    for c in CHK:
        o=v.read_chk(c)[1];b=B[c][1]
        for i in range((len(b)-32)//524):
            a=32+i*524
            if b[a:a+84]==o[a:a+84] and b[a+0x118:a+0x11A]==o[a+0x118:a+0x11A]:continue
            w=struct.unpack_from("<H",b,a+0x118)[0];num=w&0xFFF
            if num>255:num&=255          # 高位殘留
            if num==0:zero.append((c,i,b[a:a+84].split(b"\0")[0].decode("utf8","replace"),w>>12))
            d=2 if num==0 and (c,i) in DZ else len(str(num));nw=num|d<<12
            if nw!=w:n+=1;struct.pack_into("<H",b,a+0x118,nw)
    print("背號位數修正",n,"人；0 號：",zero)
    if not ap:return
    assert subprocess.run(["pgrep","-f","s2arm-host"],capture_output=True).returncode,"模擬器還開著"
    ts=int(time.time());shutil.copy2(X,os.path.dirname(T.__file__)+f"/../backup_main_before_lineups_{ts}.bin");shutil.copy2(T.MOD_RDI,T.MOD_RDI+f".bak_before_lineups_{ts}")
    T.write_chks_to_mod(dec,n2i,eo,{c:(B[c][0],bytes(B[c][1])) for c in CHK})
    tmp=T.MOD_RDI+".tmp";open(tmp,"wb").write(rdblib.crypt_bytes(bytes(dec),rdblib.RDI_KEY));os.replace(tmp,T.MOD_RDI)
    with open(X,"r+b") as f:f.write(m)
    d2=rdblib.crypt_bytes(open(T.MOD_RDI,"rb").read(),rdblib.RDI_KEY);f2,e2,n2=T.parse_rdi_layout(d2)
    assert open(X,"rb").read()==bytes(m) and all(T.read_chk_rdb(d2,n2,e2,c)[1]==bytes(B[c][1]) for c in CHK)
    print("寫入並讀回一致, overflow",T.check_overflow(d2,f2,e2))
DZ={("SEN_SCS.CHK",565),("SEN_SCS.CHK",581)}   # 真的背 "00" 的人 (檔, 格)
if __name__=="__main__":main(sys.argv[1:]==["apply"])
