#!/usr/bin/env python3
"""2026 成績＋英文名只顯示姓（2026-12-23 使用者要求）。預設試跑；--install 才寫入（先備份 RES00.RDI）。
成績欄（實測對照 2025 日職紀錄）：+0x1D4 u32＝全壘打|打擊率×1000<<10|打點<<20；+0x1D8 u32＝防禦率×100|盜壘<<22（bit14–21 不動）；
+0x1DC..DF＝勝、敗、中繼、救援。沒有＝全 1。名字：+0x00 顯示名、+0x54 名、+0xA8 姓 → 仿原版洋將 [Naylor, Josh, Naylor]。
大聯盟來源 data_2026/mlb_stats_2026（官方全季）；中職 data_2026/cpbl_2026_final.json（官網全記錄）；旅外中華隊見 ABROAD。"""
import json,os,re,shutil,struct,subprocess,sys,time,unicodedata
from collections import Counter,defaultdict
W=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,W);P=W+"/../data_2026/"
import apply_tiers_roles_2026 as T,build_cpbl_mod as B,rdblib
CPBL={3001,3003,3004,3012,3026,3034}
key=lambda x:re.sub(r"[^a-z]","",unicodedata.normalize("NFD",x).encode("ascii","ignore").decode().lower())
nn=lambda x:re.sub(r"[^\w]","",x)
txt=lambda b:b.split(b"\0")[0].decode("utf8","replace")
def sp(f):
    d=defaultdict(list)
    for x in json.load(open(P+"mlb_stats_2026/"+f))["stats"][0]["splits"]:d[key(x["player"]["fullName"])].append(x)
    return d
hb,pb=sp("hitting.json"),sp("pitching.json");CP=json.load(open(P+"cpbl_2026_final.json"))
cb={nn(r[0]):r for r in CP["01"]};cp={nn(r[0]):r for r in CP["02"]}
f3=lambda s:round(float(s)*1000) if re.match(r"[\d.]*\d",s) else 0
def bat(avg,hr,rbi,sb):return dict(avg=avg,hr=hr,rbi=rbi,sb=sb)
def pit(era,w,l,h,s):return dict(era=min(era,9999),w=[w,l,h,s])
# 旅外／二軍：採出賽最多的層級（MLB 官方小聯盟資料、npb.jp、中央社）
ABROAD={"鄭宗哲":bat(241,8,30,10),"費爾柴德":bat(285,12,38,19),"林安可":bat(220,8,29,0),"林家正":bat(313,1,13,0),
"林昱珉":pit(516,9,9,0,0),"林維恩":pit(193,3,1,0,0),"莊陳仲敖":pit(784,2,5,0,0),"陳柏毓":pit(838,0,2,0,0),"沙子宸":pit(871,3,6,1,0),
"徐若熙":pit(481,2,3,0,0),"古林睿煬":pit(750,0,1,1,0),"孫易磊":pit(264,2,1,8,0),"張峻瑋":pit(250,5,1,0,0)}
CHEN={**bat(427,72,191,63),**pit(21,27,0,0,9)}   # 使用者指定：唬爛超強投打成績
def enc(r,d):
    b=struct.unpack_from("<I",r,0x1D8)[0]
    v=(d.get("hr",1023)|d.get("avg",1023)<<10|d.get("rbi",1023)<<20)
    assert all(0<=d.get(k,0)<1023 for k in("hr","avg","rbi","sb"))
    r[0x1D4:0x1E0]=struct.pack("<II",v,d.get("era",0x3FFF)|(b&0x3FC000)|d.get("sb",1023)<<22)+bytes(d.get("w",[255]*4))
def split(n):
    w=n.split(" ")
    if len(w)==1:return "",n
    k=len(w)-1
    if w[-1] in("Jr.","Sr.","II","III","IV"):k-=1
    while k>1 and w[k-1] in("De","La","Los","Del","Van","Von","St.","Santa"):k-=1
    return " ".join(w[:k])," ".join(w[k:])
def disp(g,l):
    if not g:return l
    if re.fullmatch(r"([A-Z]\.)+",g):return g+l          # J.T.Realmuto
    return f"{g}.{l}" if (g,l) in twins else f"{g[0]}.{l}"
twins=set()
def stats(n,t,pos):
    if n=="陳威中":return CHEN,"唬爛"
    if re.match(r"[A-Z]",n):
        H,Q=hb.get(key(n),[]),pb.get(key(n),[])
        if len(H)>1:H=[x for x in H if x["team"]["id"]=={3025:119,1538:133}[t]]
        assert len(H)<2 and len(Q)<2,n
        d={}
        if pos!=1 and H and H[0]["stat"]["plateAppearances"] or n=="Shohei Ohtani":
            s=H[0]["stat"];d|=bat(f3(s["avg"]),s["homeRuns"],s["rbi"],s["stolenBases"])
        if (pos==1 or n=="Shohei Ohtani") and Q:
            s=Q[0]["stat"];e=s["era"];d|=pit(round(float(e)*100) if e[0].isdigit() else 0,s["wins"],s["losses"],s["holds"],s["saves"])
        return d,"MLB"
    k=nn(n)
    if n in ABROAD and t==2082:return ABROAD[n],"旅外"
    if pos!=1 and k in cb:r=cb[k];return bat(f3(r[2]),int(r[12]),int(r[7]),int(r[22])),"中職"
    if pos==1 and k in cp:r=cp[k];return pit(round(float(r[2])*100),int(r[8]),int(r[9]),int(r[11]),int(r[10])),"中職"
    return {},"中職"
def main():
    load=lambda:bytearray(rdblib.crypt_bytes(open(T.MOD_RDI,"rb").read(),rdblib.RDI_KEY))
    dec=load();fc,eo,n2=T.parse_rdi_layout(dec);new={};old={};cnt=Counter();none=[];show=[];names=[];extra=[];ALL=Counter()
    for f in("SEN_SCS.CHK","SEN_OB.CHK","SEN_JPN.CHK","SEN_WBC.CHK","SEN_MAIN.CHK"):
        q=defaultdict(set);O=T.read_chk_rdb(dec,n2,eo,f)[1]
        for i in range((len(O)-32)//524):
            r=O[32+i*524:32+(i+1)*524];g,l=txt(r[84:168]),txt(r[168:252]);t=struct.unpack_from("<H",r,0x11A)[0]
            if t and re.match(r"[A-Z]",g):q[(t,g[0],l)].add(g)
        twins.clear();twins.update((g,k[2]) for k,v in q.items() if len(v)>1 for g in v)
        H,O=T.read_chk_rdb(dec,n2,eo,f);M=bytearray(O);todo=[]
        for i in range((len(O)-32)//524):
            r=bytearray(O[32+i*524:32+(i+1)*524]);a,g,l=[txt(r[q:q+84]) for q in(0,84,168)];t=struct.unpack_from("<H",r,0x11A)[0]
            full=f"{g} {l}" if re.match(r"[A-Z]",g) and re.match(r"[A-Za-z]",l) else a
            if f=="SEN_MAIN.CHK":
                if a!="陳威中":continue
            elif f=="SEN_WBC.CHK":
                if t!=2082 or not a:continue
            elif t==8500 or t in CPBL or 3000<t<4000 or 1500<t<1600:
                if not a or key(full)==""and t==8500:continue
                if f=="SEN_SCS.CHK" and t not in CPBL and not re.match(r"[A-Z]",full):continue
            else:continue
            todo.append((i,r,full,t))
        en=[(split(n)[1],t) for _,_,n,t in todo if re.match(r"[A-Z]",n)];dup=Counter(en)
        for i,r,n,t in todo:
            pos=int.from_bytes(r[0x12E:0x137],"little")>>44&15
            if re.match(r"[A-Z]",n):
                g,l=split(n);d=disp(g,l)  # 使用者 2026-12-23 改要「J.Soto」格式
                r[0:0x54]=B.encode_name(d,{});r[0x54:0xA8]=B.encode_name(g,{});r[0xA8:0xFC]=B.encode_name(l,{});names.append((n,d,g,l));ALL[(d,t)]+=1
            d,src=stats(n,t,pos);enc(r,d);cnt[(f,src,bool(d))]+=1
            if not d:none.append((t,n))
            o=O[32+i*524:32+(i+1)*524];assert len(r)==524 and o[0xFC:0x1D4]==r[0xFC:0x1D4] and o[0x1E0:]==r[0x1E0:]
            if n in("Juan Soto","Shohei Ohtani","Aaron Judge","Paul Skenes","Max Muncy","陳威中","林凱威","陳傑憲","孫易磊","Mason Miller","魔鷹","吉力吉撈・鞏冠"):show.append((t,n,pos,d))
            M[32+i*524:32+(i+1)*524]=r
        # 其餘原版英文名球員（日職洋將、WBC 各隊、OB；劇情角色隊伍 0 不動）只改顯示名
        done={i for i,*_ in todo}
        for i in range((len(O)-32)//524):
            r=O[32+i*524:32+(i+1)*524];g,l=txt(r[84:168]),txt(r[168:252]);t=struct.unpack_from("<H",r,0x11A)[0]
            if i in done or not t or not re.match(r"[A-Z]",g) or not re.match(r"[A-Za-z]",l) or g==l:continue
            M[32+i*524:32+i*524+84]=B.encode_name(disp(g,l),{});extra.append((t,txt(r[:84]),disp(g,l)));ALL[(disp(g,l),t)]+=1
        new[f]=(H,bytes(M));old[f]=O
    print(cnt);print("沒有 2026 成績（清成空白）",len(none),none);print(*show,sep="\n")
    print("顯示名範例",[x[1] for x in names][::60]);print("同隊顯示名重複",[k for k,v in ALL.items() if v>1]);print("最長",sorted((x[1] for x in names),key=len)[-3:])
    print("原版英文名另改",len(extra),Counter(x[0] for x in extra).most_common(),extra[::25])
    if "--install" not in sys.argv:return print("試跑，沒有寫入")
    if subprocess.run(["pgrep","-f","s2arm-host"],capture_output=True).returncode==0:sys.exit("模擬器還開著")
    before=bytes(dec);bk=T.MOD_RDI+f".bak_before_stats_{int(time.time())}";shutil.copy2(T.MOD_RDI,bk);print("備份",bk)
    T.write_chks_to_mod(dec,n2,eo,new);t=T.MOD_RDI+".tmp";open(t,"wb").write(rdblib.crypt_bytes(bytes(dec),rdblib.RDI_KEY));os.replace(t,T.MOD_RDI)
    d=load();f2,e2,m2=T.parse_rdi_layout(d)
    for f in new:assert T.read_chk_rdb(d,m2,e2,f)[1]==new[f][1],f
    ok={eo+n2[f]*9+k for f in new for k in range(9)};assert all(x==y or i in ok for i,(x,y) in enumerate(zip(before,d))) and len(before)==len(d)
    print("讀回一致；索引只動 5 筆；overflow",T.check_overflow(d,f2,e2),"RDB",os.path.getsize(T.MOD_RDB))
main()
