#!/usr/bin/env python3
"""依 2026_cpbl_mlb_rosters.csv 重排名單並用 2026 官方成績調整能力（2026-12-22）
- MLB 30 隊：投手格放最好的投手、野手格放真正的野手；留在原隊的球員不換格子
- CPBL：只重排投手格；野手格不換人（個人應援曲綁 +0x10C 編號），只修正能力分級
- 大谷不動；不寫 pid / 隊伍 ID / RES 以外的檔案
預設只試跑；加 --install 才寫入（先備份 RES00.RDI）"""
import csv,json,os,re,shutil,struct,sys,time
from collections import Counter,defaultdict
W=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,W)
import apply_tiers_roles_2026 as T,apply_2026_csv_rosters as A,apply_appearances_2026 as AP
import build_cpbl_mod as B,build_mlb_module as M,mlb_rosters,rdblib
CSVP=W+"/../data_2026/rosters_pitches_jerseys_v2_2026.csv";APP=W+"/../data_2026/appearances_v2_2026.csv";ST=W+"/../data_2026/mlb_stats_2026"
N=T.norm_name
def num(x):
    try:return float(x)
    except Exception:return 0.0
def tm(s):
    m=re.search(r"\((\w+)\)",s);return m.group(1) if m else s.strip()
def load(g):return json.load(open(f"{ST}/{g}.json"))["stats"][0]["splits"]
# ---- 成績 ----
hit,pit,fldg={}, {}, defaultdict(lambda:defaultdict(lambda:[0,0,0,0]))
for s in load("hitting"):
    k=N(s["player"]["fullName"]);x=s["stat"]
    if k not in hit or x["plateAppearances"]>hit[k]["plateAppearances"]:hit[k]=x
for s in load("pitching"):
    k=N(s["player"]["fullName"]);x=s["stat"]
    if k not in pit or x["battersFaced"]>pit[k]["battersFaced"]:pit[k]=x
for s in load("fielding"):
    x=s["stat"];a=fldg[N(s["player"]["fullName"])][s["position"]["abbreviation"]]
    a[0]+=num(x.get("innings"));a[1]+=x.get("errors",0);a[2]+=x.get("chances",0);a[3]+=x.get("assists",0)
# 混入 2025 成績（權重 0.5），避免今年受傷的主力被低估
def blend(cur,g,key,cols):
    old={}
    for s in load(g+"_2025"):
        k=N(s["player"]["fullName"]);x=s["stat"]
        if k not in old or x[key]>old[k][key]:old[k]=x
    for k,x in list(cur.items()):
        o=old.pop(k,None);x["g26"]=x["gamesPlayed"];x["n26"]=x[key]
        if not o:continue
        if "era" in x:
            a,b=num(x["inningsPitched"]),num(o["inningsPitched"])*.5
            if a+b:x["era"]=(num(x["era"])*a+num(o["era"])*b)/(a+b)
        for c in cols:x[c]=x[c]+.5*o[c]
    for k,o in old.items():
        for c in cols:o[c]*=.5
        o["g26"]=o["n26"]=0;o["gamesStarted"]=o.get("gamesStarted",0);cur[k]=o
blend(hit,"hitting","plateAppearances",["plateAppearances","hits","atBats","homeRuns","totalBases","stolenBases","triples"])
blend(pit,"pitching","battersFaced",["battersFaced","strikeOuts","baseOnBalls"])
def table(src,key,mn,fs):
    Q=[x for x in src.values() if x[key]>=mn];o={}
    for n,f in fs.items():
        v=[f(x) for x in Q];m=sum(v)/len(v);sd=(sum((a-m)**2 for a in v)/len(v))**.5;o[n]=(f,m,sd)
    return o
HF=table(hit,"plateAppearances",200,{"avg":lambda x:x["hits"]/max(1,x["atBats"]),"hr":lambda x:x["homeRuns"]/max(1,x["plateAppearances"]),
 "iso":lambda x:(x["totalBases"]-x["hits"])/max(1,x["atBats"]),"sb":lambda x:min(.12,(x["stolenBases"]+3*x["triples"])/max(1,x["plateAppearances"]))})
PF=table(pit,"battersFaced",120,{"k":lambda x:x["strikeOuts"]/max(1,x["battersFaced"]),"bb":lambda x:-x["baseOnBalls"]/max(1,x["battersFaced"]),
 "era":lambda x:-min(9,num(x["era"]))})
def z(F,src,key,n,k,name):
    x=src.get(n)
    if not x or not x[key]:return 0.0
    f,m,sd=F[name];w=x[key]/(x[key]+k);return max(-2.5,min(3.2,(f(x)-m)/sd*w*1.15))
# ---- 名單 ----
rows=list(csv.DictReader(open(CSVP,encoding="utf-8-sig")));app={}
for r in csv.DictReader(open(APP,encoding="utf-8-sig")):
    for k in(r["player_name"],r["en_name"]):
        if k.strip():app.setdefault((r["team_abbr"].strip(),N(k) or k.strip()),r)
key=lambda s:N(s) or s.strip()
def isP(r):return "投手" in r["守備位置"] or ("後援" in r["投手定位(先發/後援)"] and not "二刀流" in r["守備位置"])
def prole(r):
    s=r["投手定位(先發/後援)"]+r["一軍角色(主力/替補)"]
    return "CP" if "CP" in s else "SP" if("SP" in s and "後援 (RP)" not in s) else "RP"
RS=[("二刀流",200),("大聯盟先發主力",100),("一軍先發主力",100),("主力先發",100),("主力終結者",100),("傷兵主力 (SP)",86),("傷兵主力 (CP)",84),("傷兵主力 (野手)",80),
 ("主力牛棚",80),("先發輪替 (SP)",74),("大聯盟輪替",70),("一軍輪替",70),("傷兵主力 (RP)",68),("先發輪替／長中繼",66),("先發支援",50),("大聯盟替補",50),("一軍替補",50),("牛棚替補",46),("傷兵／",32),("40人",15),("邊緣",12)]
def rs(r):
    for k,v in RS:
        if r["一軍角色(主力/替補)"].startswith(k):return v
    raise SystemExit("未知角色 "+r["一軍角色(主力/替補)"])
def use(r):
    b=r["2026出賽依據"].split("；")[0]
    if "未出賽" in b:return 0
    m=re.search(r"([\d.]+) 局",b) if isP(r) else re.search(r"(\d+) 打席",b);return num(m.group(1))/8 if m and isP(r) else num(m.group(1))/20 if m else 0
sc=lambda r:rs(r)+min(30,use(r))
def pos(r):
    c=re.search(r"\((\w+)\)",r["守備位置"]).group(1)
    if c=="DH":
        f={p:a[0] for p,a in fldg.get(N(r["英文名"]),{}).items() if p in M.POS_CODE and p!="P"}
        if f and max(f.values())>=20:return max(f,key=f.get)
    return c
PC=lambda r:M.POS_CODE.get(pos(r),7)
def pickF(L,n):
    L=sorted(L,key=sc,reverse=True);o=[]
    for pc,c in((2,2),(3,1),(4,1),(5,1),(6,1),(7,4)):o+=[r for r in L if PC(r)==pc][:c]
    o+=[r for r in L if r not in o][:max(0,n-len(o))];return o[:n] if len(o)>n else o
def pickP(L,n):
    L=sorted(L,key=sc,reverse=True);sp=[r for r in L if prole(r)=="SP"];cp=[r for r in L if prole(r)=="CP"][:1]
    o=sp[:5]+cp;c=5
    for r in L:
        if len(o)>=n:break
        if r in o:continue
        if prole(r)=="SP":
            if c>=(8 if rs(r)==100 else 6) and any(q not in o and prole(q)!="SP" and rs(q)>=46 for q in L):continue
            c+=1
        o.append(r)
    for r in L:
        if len(o)>=n:break
        if r not in o:o.append(r)
    return o
# ---- 能力 ----
cl=lambda v,a,b:max(a,min(b,int(round(v))))
j=T.deterministic_jitter
def bat(rec,r,slot):
    n=N(r["英文名"]) or N(r["球員姓名"]);v=rs(r);p=pos(r)
    b={100:(76,76,72,75,76,73),80:(74,74,70,74,74,71),70:(69,69,69,71,71,69),50:(65,65,67,69,69,67),32:(65,65,65,68,68,66)}.get(v,(62,62,65,67,67,65))
    x=hit.get(n)
    if v==70 and x and x["n26"]>=150 and x["n26"]/max(1,x["g26"])>=3.7:b=(74,75,71,75,75,73)  # 健康時是固定先發
    Z=lambda k:z(HF,hit,"plateAppearances",n,150,k)
    con,pw,sp,ar,fl,ca=b;ph=.65*Z("hr")+.35*Z("iso")
    con+=5*Z("avg");pw+=7*ph;sp+=5*Z("sb")
    d={"C":(2,2,4,-5),"SS":(3,4,2,2),"2B":(-1,3,2,2),"CF":(2,3,2,4),"RF":(4,0,0,1),"3B":(3,1,0,-2),"1B":(-2,-1,1,-5),"DH":(-3,-5,-3,-4),"LF":(-1,-1,-1,1)}.get(p,(0,0,0,0))
    ar+=d[0];fl+=d[1];ca+=d[2];sp+=d[3]
    f=fldg.get(n,{});c=sum(a[2] for q,a in f.items() if q!="P");e=sum(a[1] for q,a in f.items() if q!="P")
    if c>=60:
        q=max(-1.5,min(1.5,(.978-(1-e/c))/-.012*c/(c+120)));ca+=2.5*q;fl+=1.5*q
    J=lambda i:j(n+str(i),slot)
    if v==100 and Z("avg")>1.3:con+=3
    if ph>1.5:pw+=4
    tr=3 if ph>.7 else 2 if ph>-.6 else 1
    B.set_batter_stats(rec,tr,cl(con+J(1),52,95),cl(pw+J(2),50,98),cl(sp+J(3),45,93),cl(ar+J(4),52,90),cl(fl+J(5),52,90),cl(ca+J(6),52,88))
def pitch(rec,r,slot):
    n=N(r["英文名"]) or N(r["球員姓名"]);v=rs(r);ro=prole(r);Z=lambda k:z(PF,pit,"battersFaced",n,120,k)
    vel,ct,hi=(158.6,79,5) if v>=84 else (158,77,4) if v>=66 else (156.6,73,4) if v>=32 else (156,71,3)
    st={"SP":83 if v>=74 else 75,"RP":59 if v>=66 else 56,"CP":58}[ro]
    if ro!="SP":vel+=.8
    q=.6*Z("era")+.4*Z("k")
    vel+=1.7*Z("k");ct+=4*Z("bb")+1.5*Z("era")
    x=pit.get(n)
    if ro=="SP" and x and x["gamesStarted"]>=8:st+=max(-8,min(8,(num(x["inningsPitched"])/x["gamesPitched"]-5.2)*8))
    B.set_pitcher_stats(rec,cl(vel+j(n,slot)/2,152,166),cl(ct+j(n+"c",slot),62,94),cl(st+j(n+"s",slot),46,95))
    hi+=(1 if q>.8 else 0)+(1 if q>1.7 else 0)-(1 if q<-1 else 0);hi=cl(hi,3,6);i=0
    for so in T.PITCH_SLOTS:
        if rec[so] in(0,27) or so+1 not in T.PITCH_LVL_ALLOWED:continue
        rec[so+1]=max(2,hi-(1 if i>=1 else 0)-(1 if i>=3 else 0));i+=1
def setpos(rec,r,P):
    if P:M.set_position(rec,prole(r));return
    p=pos(r);M.set_position(rec,p)
    v=int.from_bytes(rec[0x12E:0x137],"little");me=(v>>44)&15;g=Counter()
    for q,a in fldg.get(N(r["英文名"]),{}).items():
        if q in M.POS_CODE and q not in("P","DH"):g[M.POS_CODE[q]]+=a[0]
    for q,i in g.items():
        if q not in(1,me) and i>=20:v=v&~(7<<(48+(q-1)*3))|((5 if i>=250 else 4 if i>=80 else 3)<<(48+(q-1)*3))
    if p=="DH" and not g:v=v&~(7<<(48+6*3))|(7<<(48+6*3))
    rec[0x12E:0x137]=v.to_bytes(9,"little")
import unicodedata
def fresh(rec,r,team,P,cp):
    nm=r["球員姓名"].strip()
    if not cp:nm=unicodedata.normalize("NFKD",nm).encode("ascii","ignore").decode()
    rec[0:0x54]=B.encode_name(nm,{});rec[0x54:0xA8]=B.encode_name("",{});rec[0xA8:0xFC]=B.encode_name(nm,{})
    rec[0x11F]=0;a=app.get((team,key(r["球員姓名"]))) or app.get((team,key(r["英文名"])))
    B.set_handedness(rec,A.parse_tb(r["投打習慣"]),skin=int(a["skin_code"]) if a else A.infer_skin(r))
    if a:
        d,_=AP.normalize_asian_appearance(a);d.pop("skin_code");rec[0x1C0:0x1D4]=AP.pack_face20(**d)
    A.set_pitch_arsenal(rec,A.parse_pitches(re.sub(r"\[\d+\] ?|無追蹤紀錄","",r["投手具體球種"] or ""),not cp,4,0) if P else [])
    if P:B.set_batter_stats(rec,1,12,18,45,70,55,50)
    else:B.set_pitcher_stats(rec,120,1,1)
def main():
    inst="--install" in sys.argv
    dec=bytearray(rdblib.crypt_bytes(open(T.MOD_RDI,"rb").read(),rdblib.RDI_KEY));fc,eo,n2i=T.parse_rdi_layout(dec)
    H,O,U={}, {}, {}
    for c in T.TARGET_CHKS:H[c],O[c]=T.read_chk_rdb(dec,n2i,eo,c);U[c]=bytearray(O[c])
    teams=[(t,"SEN_SCS.CHK",list(range(a,b)),True) for t,(a,b) in T.CPBL_SLOTS.items()]
    for x in mlb_rosters.MLB_TEAMS:
        b=U[x["chk"]];teams.append((T.INV_MLB_ABBR[x["abbr"]],x["chk"],[i for i in range((len(b)-32)//524) if not(x["chk"]=="SEN_SCS.CHK" and i<718) and struct.unpack_from("<H",b,32+i*524+0x11A)[0]==x["tid"]],False))
    rep=[];allow=defaultdict(set)
    for t,chk,slots,cp in teams:
        b=U[chk];L=[];seen=set()
        for r in rows:
            if tm(r["球隊"])==t and key(r["英文名"] or r["球員姓名"]) not in seen:seen.add(key(r["英文名"] or r["球員姓名"]));L.append(r)
        rec=lambda s:b[32+s*524:32+(s+1)*524]
        nm=lambda s:rec(s)[:84].split(b"\0")[0].decode("utf-8","replace").strip()
        pc=lambda s:(int.from_bytes(rec(s)[0x12E:0x137],"little")>>44)&15
        PS=[s for s in slots if pc(s)==1];FS=[s for s in slots if pc(s)!=1]
        by={}
        for r in L:by.setdefault(key(r["球員姓名"]),r);by.setdefault(key(r["英文名"]),r)
        oh=[s for s in slots if "Ohtani" in nm(s)];FS=[s for s in FS if s not in oh]
        Ps=[r for r in L if isP(r)];Fs=[r for r in L if not isP(r) and "二刀流" not in r["守備位置"]]
        if cp:
            for s in FS:
                r=by.get(key(nm(s)))
                if r and not isP(r):
                    # 只有名單是一軍先發、但能力低於主力水準的才上調
                    x=bytearray(rec(s));con=int.from_bytes(x[0x12E:0x136],"little")>>2&127
                    if rs(r)==100 and con<68:
                        T.apply_batter_ratings(x,False,"中",True,pos(r),False,j(nm(s),s),0);b[32+s*524:32+(s+1)*524]=x;rep.append((t,s,"能力上調",nm(s),nm(s)))
            F=[]
        else:F=pickF(Fs,len(FS))
        extra=0 if cp else max(0,len(FS)-len(F));P=pickP(Ps,len(PS)+extra)
        for want,S,isp in((P[:len(PS)],PS,True),(F+P[len(PS):],[] if cp else FS,False)):
            W2=list(want);stay={}
            for s in S:
                r=by.get(key(nm(s)))
                if r in W2:stay[s]=r;W2.remove(r)
            free=[s for s in S if s not in stay]
            for r in W2:
                if isp:s=min(free,key=lambda s:((rec(s)[0x137]&8>0)!=(prole(r)=="SP"),s))
                else:s=min(free,key=lambda s:(M.POS_CODE.get(pos(r),7)!=ORIG[chk][s],s)) if not isP(r) else free[-1]
                free.remove(s);x=bytearray(rec(s));old=nm(s);fresh(x,r,t,isP(r),cp);b[32+s*524:32+(s+1)*524]=x;allow[chk].add(s);stay[s]=r;rep.append((t,s,"換人",old,r["球員姓名"]))
            assert not free or cp,(t,free)
            for s,r in stay.items():
                x=bytearray(rec(s));p=isP(r)
                x[0x118]=A.parse_num(r["背號"])&255;setpos(x,r,p)
                if cp:
                    if s in allow[chk]:
                        v=rs(r);T.apply_pitcher_ratings(x,False,"強" if v>=100 else "中" if v>=66 else "弱",v>=80,{"CP":"CL"}.get(prole(r),prole(r)),j(nm(s),s),0)
                else:(pitch if p else bat)(x,r,s)
                b[32+s*524:32+(s+1)*524]=x
        if not cp:
            c=Counter(pc(s) for s in slots);assert c[2]>=1 and all(c[k] for k in(3,4,5,6)) ,(t,c)
    # ---- 檢查 ----
    keep=[(0xFC,0x118),(0x119,0x11E),(0x120,0x12E),(0x13B,0x154),(0x164,0x1C0),(0x1D4,524)];bad=0
    for c in U:
        assert len(U[c])==len(O[c]) and U[c][:32]==O[c][:32]
        for s in range((len(O[c])-32)//524):
            o=O[c][32+s*524:32+(s+1)*524];m=U[c][32+s*524:32+(s+1)*524]
            bad+=sum(o[a:z_]!=m[a:z_] for a,z_ in keep)
            if o!=m:bad+=sum(m[q]==0 for q in T.PITCH_SLOTS)+(m[0x161]!=0)
            if o!=m and s not in allow[c]:bad+=o[:0xFC]!=m[:0xFC] or o[0x1C0:0x1D4]!=m[0x1C0:0x1D4] or o[0x11E]!=m[0x11E]
    print("不該動的欄位被動到:",bad);assert not bad
    print("換人",sum(x[2]=="換人" for x in rep),"能力上調",sum(x[2]=="能力上調" for x in rep))
    json.dump(rep,open(os.environ.get("REP","/dev/null"),"w"),ensure_ascii=False)
    if os.environ.get("OUTD"):
        for c in U:open(os.environ["OUTD"]+"/"+c,"wb").write(U[c])
    if not inst:print("試跑完成，沒有寫入");return
    bk=T.MOD_RDI+f".bak_before_rosterv3_{int(time.time())}";shutil.copy2(T.MOD_RDI,bk);print("備份",bk)
    T.write_chks_to_mod(dec,n2i,eo,{c:(H[c],bytes(U[c])) for c in U})
    tmp=T.MOD_RDI+".tmp";open(tmp,"wb").write(rdblib.crypt_bytes(bytes(dec),rdblib.RDI_KEY));os.replace(tmp,T.MOD_RDI)
    d2=rdblib.crypt_bytes(open(T.MOD_RDI,"rb").read(),rdblib.RDI_KEY);f2,e2,n2=T.parse_rdi_layout(d2)
    for c in U:assert T.read_chk_rdb(d2,n2,e2,c)[1]==bytes(U[c])
    print("寫入並讀回一致, overflow",T.check_overflow(d2,f2,e2))
ORIG={}
_b=json.load(open(ST+"/orig_pos.json"))
for c,v in _b.items():ORIG[c]=v
if __name__=="__main__":main()
