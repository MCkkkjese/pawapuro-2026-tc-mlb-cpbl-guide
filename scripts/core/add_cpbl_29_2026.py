#!/usr/bin/env python3
"""中職補 29 位缺席主力（2026-12-22 使用者定案）。預設試跑；--install 才寫入（先備份 RES00.RDI）。
只改 SEN_SCS.CHK 的 29 格；球員編號 +0x109/+0x10C 與隊伍 ID 不動（應援曲綁編號，之後要跑 rebuild_cheers_2026.py）。"""
import csv,json,os,re,shutil,struct,sys,time,zipfile
W=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,W)
import apply_tiers_roles_2026 as T,apply_2026_csv_rosters as A,apply_appearances_2026 as AP,build_cpbl_mod as B,build_mlb_module as M,rdblib
P=json.load(open(W+"/../data_2026/cpbl_29_players.json"));D=json.load(open(W+"/../data_2026/cpbl_batting_2024_2026.json"))
IN={"樂天":"陳晨威 林子偉 林泓育 林政華 梁家榮 林智平 威克 成晉 林立 何品室融","富邦":"范國宸 張育成 王苡丞 孔念恩 申皓瑋 池恩齊 葉子霆","台鋼":"吳念庭 劉時豪 曾昱磬 郭阜林 宋柏翰 永田颯太郎","統一":"蘇智傑 張翔","中信":"張仁瑋 許基宏","味全":"吉力吉撈．鞏冠 劉俊緯"}
OUT={"樂天":{551:"林禹叡",539:"邱勝宥",543:"杜禹鋒",550:"鍾玉成",553:"游承勳",548:"董順傑",552:"曾冠傑",554:"林承飛",544:"張趙紘",542:"陳佳樂"},"富邦":{583:"邦力多",577:"蔡袁華辰",582:"豊暐",576:"楊泯貽",580:"陳真",571:"辛元旭",573:"高捷"},"台鋼":{699:"陳文杰",714:"陳文杰",715:"陳文杰",716:"陳文杰",717:"陳文杰",692:"黃秉揚"},"統一":{598:"柯育民",602:"陳重廷"},"中信":{637:"林志綱",631:"陳統恩"},"味全":{656:"姚冠瑋",663:"石翔宇"}}
BACK={"威克":"WALKER","永田颯太郎":"NAGATA","吉力吉撈．鞏冠":"GILJEGILJAW"}
def back(n,en):
    if n in BACK:s=BACK[n]
    else:
        w=re.sub(r"[^A-Za-z ]","",en).split();s="".join(x[0].upper()+"." for x in w[1:])+w[0].upper()
    assert len(s)<=12,s
    return s,bytes(27 if c=="." else ord(c)-64 for c in s).ljust(12,b"\0")
def mix(n):
    t=dict.fromkeys(("pa","ab","h","hr","tb","sb"),0.0)
    for y,w in(("2026",1),("2025",.6),("2024",.35)):
        for k in t:t[k]+=w*D[y].get(n,{}).get(k,0)
    return t
cl=lambda v,a,b:max(a,min(b,v))
def rate(rec,n,role,pos,slot):
    m=mix(n);k=120  # 打席少的往聯盟平均拉
    avg=(m["h"]+.255*k)/(m["ab"]+k);iso=(m["tb"]-m["h"]+.085*k)/(m["ab"]+k);sb=(m["sb"]+.012*k)/(m["pa"]+k)
    sc=2*avg+iso;st=role.startswith("一軍先發主力")
    tier=("強",True) if sc>=.655 and m["pa"]>=350 else ("中",True) if st or sc>=.625 else ("中",False) if sc>=.585 else ("弱",True)
    T.apply_batter_ratings(rec,False,tier[0],tier[1],pos,False,0,0)
    v=int.from_bytes(rec[0x12E:0x136],"little");q=[v>>(2+7*i)&127 for i in range(6)];tr=v&3
    q[0]+=round(cl((avg-.265)*110,-3,4));q[1]+=round(cl((iso-.10)*70,-4,7));q[2]+=round(cl((sb-.018)*180,-3,9))
    if iso<.055:tr=min(tr,1)
    B.set_batter_stats(rec,tr,*[cl(x,50,85) for x in q]);return tier,q,tr+1,"AVG %.3f ISO %.3f PA %d"%(avg,iso,m["pa"])
def main():
    dec=bytearray(rdblib.crypt_bytes(open(T.MOD_RDI,"rb").read(),rdblib.RDI_KEY));fc,eo,n2i=T.parse_rdi_layout(dec)
    H,O=T.read_chk_rdb(dec,n2i,eo,"SEN_SCS.CHK");b=bytearray(O);slots=set()
    for t in IN:
        L=IN[t].split();free=list(OUT[t]);assert len(L)==len(free);todo=[]
        pc=lambda s:(int.from_bytes(O[32+s*524+0x12E:32+s*524+0x137],"little")>>44)&15
        pos=lambda n:re.search(r"\((\w+)\)",P[n]["row"][5]).group(1)
        for n in L:
            c=[s for s in free if pc(s)==M.POS_CODE.get(pos(n),7)]
            if c:todo.append((n,c[0]));free.remove(c[0])
        todo+=list(zip([n for n in L if n not in dict(todo)],list(free)))
        for n,s in todo:
            r=P[n]["row"];a=P[n]["face"];x=bytearray(b[32+s*524:32+(s+1)*524]);old=x[:84].split(b"\0")[0].decode()
            assert old==OUT[t][s] and t in r[1] and pc(s)!=1,(old,s,r)
            x[0:0x54]=B.encode_name(n,{});x[0x54:0xA8]=B.encode_name("",{});x[0xA8:0xFC]=B.encode_name(n,{})
            bk,x[0xFC:0x108]=back(n,r[4])
            x[0x118]=int(r[2]);x[0x11F]=0;B.set_handedness(x,A.parse_tb(r[9]),skin=int(a["skin_code"]))
            d,_=AP.normalize_asian_appearance(a);d.pop("skin_code");x[0x1C0:0x1D4]=AP.pack_face20(**d)
            A.set_pitch_arsenal(x,[]);B.set_pitcher_stats(x,120,1,1)
            M.set_position(x,pos(n));info=rate(x,n,r[6],pos(n),s)
            assert len(x)==524;b[32+s*524:32+(s+1)*524]=x;slots.add(s)
            print(f"{t} {s} {old}→{n} #{x[0x118]} {r[9]} {pos(n)} {bk} 彈{info[2]}",info[0],info[1],info[3])
    # 檢查：只動 29 格，且編號／隊伍等欄位不變
    assert len(b)==len(O) and b[:32]==O[:32] and len(slots)==29
    for s in range((len(O)-32)//524):
        o=O[32+s*524:32+(s+1)*524];m=b[32+s*524:32+(s+1)*524]
        if s not in slots:assert o==m;continue
        for p,z in((0x108,0x118),(0x119,0x11E),(0x120,0x12E),(0x13B,0x154),(0x164,0x1C0),(0x1D4,524)):assert o[p:z]==m[p:z],(s,hex(p))
        assert m[0x161]==0 and all(m[q]!=0 for q in T.PITCH_SLOTS)
    print("檢查通過，29 格")
    if "--install" not in sys.argv:print("試跑，沒有寫入");return
    bk=T.MOD_RDI+f".bak_before_cpbl29_{int(time.time())}";shutil.copy2(T.MOD_RDI,bk);print("備份",bk)
    T.write_chks_to_mod(dec,n2i,eo,{"SEN_SCS.CHK":(H,bytes(b))});t=T.MOD_RDI+".tmp";open(t,"wb").write(rdblib.crypt_bytes(bytes(dec),rdblib.RDI_KEY));os.replace(t,T.MOD_RDI)
    d2=rdblib.crypt_bytes(open(T.MOD_RDI,"rb").read(),rdblib.RDI_KEY);f2,e2,n2=T.parse_rdi_layout(d2)
    assert T.read_chk_rdb(d2,n2,e2,"SEN_SCS.CHK")[1]==bytes(b);print("寫入並讀回一致, overflow",T.check_overflow(d2,f2,e2))
main()
