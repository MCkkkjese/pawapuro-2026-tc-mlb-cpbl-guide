"""25 座大聯盟球場：球員進出點與 11 個板凳人員改到我們自己的休息室（1227a）。python patch_dugout.py [apply|--revert]（不給＝試算；環境變數 MAIN 可改目標檔）
遊戲真正的休息室位置寫死在主程式，不讀 GDS 的 BENCH_POS：
  進出點 0x27F3E40：球場編號 → 對照表 0x42D750C → 0x42FAC78（每筆 24 位元組：一壘側 xyz、三壘側 xyz，單位 0.1m）→ 全域 0x112966F8，所有球員進出場都用（取值 0x29D83B0，離此點 1m 內隱形）
  板凳人員 0x2AFE770：編號 → 相對位移表 0x42FD8AC → 11 筆×36 位元組（一壘側 xyz 角度、三壘側 xyz 角度、旗標）
大聯盟球場大多共用第 13 筆通用點，所以會從看台或牆裡跑出來。新表放在 0x3784260~0x37872B8（OpenSSL Blowfish/CAST5 常數表，遊戲用不到），座標來自 TheShow球場/反組譯/定點_*.json（選點.py）。
日職、北海道、西宮、大阪、WBC 球場的數值原封不動。原內容存 patch_dugout.bin。"""
import os,sys,struct,json,time,shutil,hashlib
F=os.environ.get("MAIN") or "/Volumes/威中Mac/本地switch/games/2026-2027/image/mac/main.patched.bin";H=os.path.dirname(os.path.abspath(__file__));J=H+"/../TheShow球場/反組譯/定點_%s.json"
ID=dict(KOBE=6,SHIMIN=0xd,BOCCYAN=0xe,BLUE=0xf,KASENJIKI=0x10,SCHOOL=0x11,UNIV=0x12,CROWN=0x15,DECK=0x16,MALL=0x17,AQUA=0x18,KURASHIKI=0x19,MATSUYAMA=0x1a,AZUMA=0x1b,PFONE1=0x1c,PFONE2=0x1d,PFONE3=0x1e,PFONE4=0x1f,ERICA=0x20,HEATH=0x22,IRIS=0x23,KENAF=0x24,NUTMEG=0x28,RADISH=0x29,SALVIA=0x2a)
R,E=0x3784260,0x37872B8;IDX,ANC,BEN=0x42D750C,0x42FAC78,0x42FD8AC
def adrp(pc,t,rd):v=(t>>12)-(pc>>12)&0x1fffff;return 0x90000000|(v&3)<<29|(v>>2)<<5|rd
def add(t,rd):return 0x91000000|(t&0xfff)<<10|rd<<5|rd
def build(b):
    """b＝未改的主程式 → {位址:位元組}"""
    I=lambda a,n:struct.unpack_from("<%di"%n,b,a);idx=I(IDX,44);off=list(I(BEN,44));A=[b[ANC+24*k:ANC+24*k+24] for k in idx]+[b[ANC+24*13:ANC+24*14]];p=R+24*45;W={}
    for n,i in ID.items():
        d=json.load(open(J%n));u,v=d["1"],d["-1"];A[i]=struct.pack("<6f",*[round(x*10,1) for x in u["anchor"]+v["anchor"]])
        L=b""
        for j in range(11):L+=struct.pack("<8f",*[round(x*10,1) for x in u["bench"][j]],round(u["rot"],1),*[round(x*10,1) for x in v["bench"][j]],round(v["rot"],1))+b[BEN+off[i]+36*j+32:BEN+off[i]+36*j+36]
        W[p]=L;off[i]=p-BEN;p+=len(L)
    assert p<=E,hex(p);W[R]=b"".join(A);W[IDX]=struct.pack("<44i",*range(44));W[BEN]=struct.pack("<44i",*off)
    W[0x27F3F0C]=struct.pack("<3I",0x52800000|44<<5|8,adrp(0x27F3F10,R,9),add(R,9));return W
def main():
    b=bytearray(open(F,"rb").read());rev="--revert" in sys.argv;O=H+"/patch_dugout.bin";SP=[(R,E-R),(IDX,176),(BEN,176),(0x27F3F0C,12)]
    on=struct.unpack_from("<I",b,0x27F3F0C)[0]!=0x528001A8;print("目前","已套用" if on else "未套用",hashlib.md5(b).hexdigest())
    S={int(l.split()[0],16) for f in("main.sites.tsv","main.widen.tsv","main.gates.tsv") for l in open("/Volumes/威中Mac/本地switch/games/2026-2027/image/mac/"+f) if l.startswith("0x")};assert not any(a-4<=s<a+n+4 for a,n in SP for s in S)
    if not on:
        assert struct.unpack_from("<4I",b,0x27F3F0C)[1:]==(adrp(0x27F3F10,ANC,9),add(ANC,9),0x5280030A);old=b"".join(bytes(b[a:a+n]) for a,n in SP)
        if not os.path.exists(O):open(O,"wb").write(old)
        assert open(O,"rb").read()==old
    else:   # 先還原再重算，可直接重套新座標
        old=open(O,"rb").read();p=0
        for a,n in SP:b[a:a+n]=old[p:p+n];p+=n
    if not rev:
        for a,x in build(bytes(b)).items():b[a:a+len(x)]=x
    if len(sys.argv)<2:return print("不寫入")
    bk=F+f".bak_before_dugout_{int(time.time())}";shutil.copy2(F,bk);open(F+".tmp","wb").write(b);shutil.copymode(F,F+".tmp");os.replace(F+".tmp",F);print("寫入完成",hashlib.md5(b).hexdigest(),"備份",bk)
if __name__=="__main__":main()
