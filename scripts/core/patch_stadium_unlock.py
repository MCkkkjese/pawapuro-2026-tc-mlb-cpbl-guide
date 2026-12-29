"""球場選單：全部日夜皆可選、三座上鎖球場（クラウン／パワテレ／クロノス）直接可用、
換骨架的格子改成戶外球場並指向骨架（PFONE2）的光照圖。只動 main.patched.bin，不動存檔；付費 DLC 的檢查不改。
python patch_stadium_unlock.py [apply|--revert]   （不給＝試算）"""
import os,struct,subprocess,sys,time,shutil,hashlib,json
F="/Volumes/威中Mac/本地switch/games/2026-2027/image/mac/main.patched.bin";J=os.path.join(os.path.dirname(os.path.abspath(__file__)),"patch_stadium_unlock.json")
u32=lambda b,a:struct.unpack_from("<I",b,a)[0];NOP=0xd503201f
# cmp #0x2a / b.eq / cmp #0x29 / b.eq / cmp #0x15 / (ldr) / b.ne 已解鎖
LOCK=[0x877a9c,0xbba874,0xd0f30c,0x264f520]+[0x26534a0+0x80*i for i in range(8)]+[0x2654840,0x26557fc,0x2656134,0x2656598,0x2721ed4]   # 各處 cmp #0x29 的位址
SLOTS=(0x0e,0x12,0x15,0x16,0x17,0x18,0x1e,0x1f,0x20,0x22,0x24,0x28,0x29,0x2a);DON=0x1d   # 換骨架的球場代號、PFONE2
# 位址：(原字串位元組長度上限, 新字)；日職三座與西宮、大阪是更正之前標錯的名字
TXT={0x2f10754:(15,"進步球場"),0x3064797:(9,"守護者"),0x2f984ad:(18,"密爾瓦基球場"),0x301f711:(14,"藍鳥球場"),0x356d11a:(5,"TOR"),0x2f10776:(12,"老虎球場"),0x35f2f0e:(3,"DET"),0x356d105:(20,"德州環球球場"),0x34e4654:(11,"遊騎兵"),0x36c05a2:(33,"匹茲堡 PNC 球場"),0x334e842:(24,"海盜球場"),0x311c0b1:(12,"紅雀球場"),0x32c6a8a:(30,"明尼蘇達目標球場"),0x329b3db:(15,"雙城球場"),0x3282428:(36,"堪薩斯考夫曼球場"),0x345d542:(12,"皇家球場"),0x2f55017:(27,"辛辛那提大美國球場"),0x356d120:(30,"loanDepot 馬林魚球場"),0x35f2f1d:(18,"阪急西宮球場"),0x301f73c:(12,"西宮球場"),0x30647be:(12,"大阪球場"),0x306933f:(9,"天使場"),0x30ec7c0:(15,"甲骨文球場"),0x3703377:(7,"小熊"),0x36363de:(22,"瑞格利球場"),0x37027aa:(28,"ZOZO 海洋球場"),0x35af68c:(13,"ZOZO海洋"),0x3391a8b:(21,"貝魯納巨蛋"),0x33d5569:(12,"西武巨蛋"),0x35276a6:(40,"樂天行動 最強公園宮城"),0x33d5576:(18,"樂天行動")}
HOME={16:("德州遊騎兵",0x20),18:("多倫多藍鳥",0x24),19:("克里夫蘭守護者",0x0e),20:("密爾瓦基釀酒人",0x18),22:("明尼蘇達雙城",0x28),23:("堪薩斯市皇家",0x29),24:("底特律老虎",0x22),27:("辛辛那提紅人",0x2a),28:("聖路易紅雀",0x15),29:("海盜",0x1e)}   # 對戰預設主場
def build(b,live=True):
    """回傳 {位址:(新位元組,說明)}"""
    P={}
    def put(a,v,why):P[a]=(v if isinstance(v,bytes) else struct.pack("<I",v),why)
    for T,n in((0x42b0960,40),(0x42b0dbc,40)):   # 40 格選單表：+0x10 日夜限制、+0x14 可上鎖
        for i in range(n):
            a=T+24*i;lim=u32(b,a+0x10);f=u32(b,a+0x14);assert u32(b,a)<0x2d and lim<3 and f in(0,1,0x100),hex(a)
            if lim:put(a+0x10,0,f"選單 {u32(b,a):#x} 日夜皆可")
            if f&1:put(a+0x14,f&~1,f"選單 {u32(b,a):#x} 不上鎖")
    for a in LOCK:
        k=lambda x,v:x&0xfffffc1f==0x7100001f|v<<10
        assert k(u32(b,a),0x29) and k(u32(b,a+8),0x15) and (k(u32(b,a-8),0x2a) or k(u32(b,a-12),0x2a)) and u32(b,a-4)&0xff00001f==0x54000000 and u32(b,a+4)&0xff00001f==0x54000000,hex(a)
        c=a+12
        if u32(b,c)&0xff00001f!=0x54000001:c+=4
        w=u32(b,c);assert w&0xff00001f==0x54000001,hex(c);d=(w>>5&0x7ffff);d-=(d>>18)<<19
        put(a-4,NOP,"上鎖判斷");put(a+4,NOP,"上鎖判斷");put(c,0x14000000|d&0x3ffffff,"一律視為已解鎖")
    assert u32(b,0x264f4e8)&0xff00001f==0x54000000;put(0x264f4e8,NOP,"隨機球場也能抽到")
    # 建表函式：+0xbe 夜間可用 strb wzr → strb w3（w3＝0x101）
    for a in(0x2def424,0x2def3b0,0x2def3a0,0x2def384,0x2def300,0x2def2e0,0x2def2c0,0x2def810,0x2defa60,0x2defdc4):w=u32(b,a);assert w&0xffc0001f==0x3900001f,hex(a);put(a,w&~0x1f|3,"夜間可用")
    put(0x2def29c,0x79000000|(0xe8c//2)<<10|8<<5|3,"大通 日夜皆可");put(0x2def478,0x79000000|(0x16ac//2)<<10|8<<5|3,"クロノス 日夜皆可")
    # 巨蛋旗標（+0x21）關掉、戶外旗標（+0x22）打開
    for a in(0x2defdf4,0x2defae8,0x2defba8,0x2defbac,0x2defbb0):w=u32(b,a);assert w&0xffc00000==0x79000000,hex(a);put(a,w|0x1f,"不是巨蛋")
    a=0x2def984;assert (u32(b,a),u32(b,a+4))==(0x52802001,0x72a00021);put(a,0x52800001,"PTV 戶外、不是巨蛋")
    a=0x2defb44;w=u32(b,a);assert w==0x79000000|(0x1064//2)<<10|8<<5|13,hex(w);put(a,w|31,"PTV 旗標同美粒果")
    for a,r in((0x2def8d4,9),(0x2deffb4,10)):w=u32(b,a);assert w==0xb8000000|0x22<<12|r<<5|31,hex(w);put(a,0x39000000|0x22<<10|r<<5|3,"戶外")
    # 缺的檔名：借用沒有檔案的イエロー／寿司ドーム的字串位置
    S={0x2f97f48:(b"DYELLOW\0",b"NERICA\0\0"),0x30a8ed5:(b"DGINGER\0",b"DRADISH\0")};g=b.find(b"\0CGINGER.CHK\0")+1;S[g]=(b"CGINGER.CHK\0",b"NNUTMEG\0CHK\0")
    for a,(o,n) in S.items():assert b[a:a+len(o)]==o,hex(a);put(a,n,"檔名 "+n.split(b"\0")[0].decode())
    N=(0x54093f8,0x54096a8,0x5418b18);D=(0x5409550,0x5409800,0x5418c70)
    for T,i,p,o in[(t,0x20,0x2f97f48,b"DERICA\0") for t in N]+[(t,0x28,g,b"DNUTMEG\0") for t in N]+[(t,0x29,0x30a8ed5,b"NRADISH\0") for t in D]:
        a=T+8*(i-1);q=struct.unpack_from("<Q",b,a)[0];assert b[q:q+len(o)]==o,(hex(a),b[q:q+8]);put(a,struct.pack("<Q",p),"檔名指標")
    a=0x53d0e50;assert b[struct.unpack_from("<Q",b,a)[0]]==0 and b[0x339103b:0x339104b]==b"CMP_BG_SN48.CHK\0";put(a,struct.pack("<Q",0x339103b),"クロノス 日間背景圖（原本是空字串）")
    h=struct.unpack_from("<H",b,0x42fe664+2*(DON-1))[0]
    for i in SLOTS:put(0x42fe664+2*(i-1),struct.pack("<H",h),f"光照圖 {i:#x} → PFONE2")
    if live:
        for a,(n,t) in TXT.items():
            t=t.encode();assert len(t)<=n and b[a-1]==0 and b.index(b"\0",a)-a<=n,(hex(a),t.decode(),len(t),n);put(a,t+b"\0"*(n-len(t)),"球場名稱")
        for i,(n,v) in HOME.items():
            r=0x5ACAE08+i*0x70;q=struct.unpack_from("<Q",b,r)[0];assert b[q:b.index(b"\0",q)].decode()==n,(i,n);put(r+0x58,v,"主場 "+n)
    return P
def main(m):
    b=bytearray(open(F,"rb").read());N=len(b)
    if m=="--revert":R=json.load(open(J));P={int(a,16):(bytes.fromhex(o),"還原") for a,o,n in R};assert all(b[int(a,16):][:len(n)//2]==bytes.fromhex(n) for a,o,n in R),"現值不符"
    else:P=build(bytes(b))
    rec=[(hex(a),b[a:a+len(v)].hex(),v.hex()) for a,(v,_) in sorted(P.items())]
    for a,(v,w) in sorted(P.items()):b[a:a+len(v)]=v
    print("修改",len(P),"處")
    if m not in("apply","--revert"):return bytes(b),P
    if subprocess.run(["pgrep","-f","s2arm-host"],capture_output=True).stdout:sys.exit("模擬器開著，未修改")
    bk=F+f".bak_before_stadium_unlock_{int(time.time())}";shutil.copy2(F,bk)
    if m=="apply":json.dump(rec,open(J,"w"))
    open(F+".tmp","wb").write(b);shutil.copymode(F,F+".tmp");os.replace(F+".tmp",F);c=open(F,"rb").read();o=open(bk,"rb").read();assert c==bytes(b) and len(c)==N
    ok={x for a,(v,_) in P.items() for x in range(a,a+len(v))};bad=[a+k for a in range(0,N,65536) if c[a:a+65536]!=o[a:a+65536] for k in range(min(65536,N-a)) if c[a+k]!=o[a+k] and a+k not in ok];assert not bad
    print("OK 備份",bk,"MD5",hashlib.md5(c).hexdigest())
if __name__=="__main__":main(sys.argv[1] if len(sys.argv)>1 else "")
