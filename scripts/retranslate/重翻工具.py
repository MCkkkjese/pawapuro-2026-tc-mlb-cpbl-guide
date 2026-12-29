#!/usr/bin/env python3
"""主程式譯文重做工具（不花 AI token 的部分都在這裡）
  重翻工具.py make    從現行主程式挑出 Google 機翻的字串，依位置排序切批 → 待翻/NNN.tsv（編號、最多字數、日文）
  重翻工具.py check   檢查 已翻/NNN.tsv，合格的收進 合格譯文.json，不合格的列到 待翻/補NNN.tsv
只讀遊戲檔，不寫入遊戲。"""
import json,re,sys,os,glob,collections
H=os.path.dirname(os.path.abspath(__file__));W="/Volumes/威中Mac/實況野球2026/拆包遊戲/pawapuro2026/work/"
MAIN="/Volumes/威中Mac/本地switch/games/2026-2027/image/mac/main.patched.bin"
KANA=re.compile("[ぁ-んァ-ヶ]");TOK=re.compile(r"%[-+0-9.#*]*[sdifuxXc%]|<[^<>\n]{1,40}>");READ=re.compile(r"^([^、。！？\s／]{1,8})／[ぁ-んァ-ヶー・]+$")
BALL=re.compile("投手|打者|打撃|守備|走塁|球|塁|試合|選手|安打|本塁|三振|リーグ|チーム|監督|ペナント|サクセス|マイライフ|能力|設定|選択|セーブ|ボタン|得点|打率|ベンチ|スタメン|キャッチャー|ピッチャー|バット|バッティング")
SIMP=set("这们来对时说过还没为个学开关东车见长门问间听书买卖读写让认识话语请谁边进远连运动员应该战胜败队员级练习赛场击投垒")-set("來對時說過學員動場投習")
SIMP-=set("员该投场级")|set("动");N=250
def rows():
    b=open(MAIN,"rb").read()
    for s in json.load(open(W+"rodata_jp_all.json"))["strings"]:
        t=b[s["va"]:s["va"]+s["len"]].split(b"\0")[0].decode("utf8","replace")
        if t and t!=s["jp"]:yield s["va"],s["len"],s["jp"],t
def load():
    J=lambda f:json.load(open(W+f))
    R=list(rows());ui=J("translations_zhtw.json");g=set(J("phase4_gtrans_done.json"))|set(J("phase4_gtrans_sweep.json"));p4=J("phase4_translations_zhtw.json");old=J("translations_clean_dialogue.json")
    bad={};cnt=collections.defaultdict(set)
    for v,l,j,t in R:cnt[t].add(j)
    for v,l,j,t in R:
        if j in ui:continue
        if j in g or (j not in p4 and j in old):
            o=bad.get(j);bad[j]=(v if not o else o[0],l if not o else min(l,o[1]),t)
    return R,bad,cnt
def main():
    R,bad,cnt=load();fix={}
    if sys.argv[1:]==["make"]:
        for j in list(bad):
            m=READ.match(j)
            if m and len(m[1].encode())<=bad[j][1]:fix[j]=m[1];del bad[j]          # 「漢字／讀音」只留漢字，不必翻
        json.dump(fix,open(H+"/規則譯文.json","w"),ensure_ascii=False,indent=0)
        q=sorted((not BALL.search(j),v,j) for j,(v,l,t) in bad.items());idx={}
        for f in glob.glob(H+"/待翻/[0-9]*.tsv"):os.remove(f)
        for i in range(0,len(q),N):
            with open(f"{H}/待翻/{i//N+1:03d}.tsv","w") as h:
                for k,(nb,v,j) in enumerate(q[i:i+N],i+1):
                    idx[k]=[j,bad[j][1]];h.write(f"{k}\t{bad[j][1]//3}\t"+j.replace("\n","⏎")+"\n")
        json.dump(idx,open(H+"/編號表.json","w"),ensure_ascii=False)
        nb=sum(not x[0] for x in q);tot=sum(len(x[2]) for x in q);hall=sum(1 for x in q if len(cnt[bad[x[2]][2]])>=8)
        print(f"規則可解 {len(fix)}；要重翻 {len(q)} 條 {tot} 字，{(len(q)-1)//N+1} 批（前 {nb} 條是棒球／介面，{(nb-1)//N+1} 批）；其中譯文與 8 句以上不同日文共用的明顯亂翻 {hall} 條")
        return
    idx=json.load(open(H+"/編號表.json"));glyph=set("".join(t for *_,t in R));P=H+"/合格譯文.json";ok=json.load(open(P)) if os.path.exists(P) else {};fail=[]
    why=collections.Counter()
    for f in sorted(glob.glob(H+"/已翻/*.tsv")):
        for ln in open(f,encoding="utf-8-sig"):
            a=ln.rstrip("\n").split("\t")
            if len(a)<2 or a[0] not in idx:continue
            j,l=idx[a[0]];t=a[-1].strip(" ").replace("⏎","\n");e=None
            if t=="＝":ok[j]=j;continue          # 原文照放（禁用詞清單等不可改的字串）
            if not t:e="空白"
            elif len(t.encode())>l:e="太長"
            elif sorted(TOK.findall(t))!=sorted(TOK.findall(j)):e="控制碼不符"
            elif KANA.search(t):e="殘留假名"
            elif set(t)&SIMP:e="簡體字"
            elif set(t)-glyph:e="字型沒有："+"".join(sorted(set(t)-glyph))
            elif t.count("\n")>j.count("\n"):e="多了換行"
            if e:why[e[:5]]+=1;fail.append((a[0],l//3,j.replace("\n","⏎"),e))
            else:ok[j]=t
    json.dump(ok,open(P,"w"),ensure_ascii=False,indent=0);fail=[x for x in fail if idx[x[0]][0] not in ok]
    with open(H+"/待翻/補翻.tsv","w") as h:h.writelines("\t".join(map(str,x))+"\n" for x in fail)
    print("合格累計",len(ok),"/",len(idx),"；不合格",len(fail),dict(why))
if len(sys.argv)<2:sys.exit(__doc__)
main()
