"""主場自動選綁定球場＋復原隊名（1224k）。python patch_home_stadium.py [apply|--revert]（不給＝試算）
對戰模式選完先攻後攻後（0x2661EC8）用「主場隊」查 0x2662664 得到球場，它讀的是執行期表（0x51BFE60 等），
以前只改了顯示表（0x5ACAE08），十支大聯盟隊與遊騎兵因此還會選到日職球場。這裡讓兩份表一致。"""
import hashlib,json,os,shutil,struct,subprocess,sys,time
F="/Volumes/威中Mac/本地switch/games/2026-2027/image/mac/main.patched.bin";H=os.path.dirname(os.path.abspath(__file__));J=H+"/patch_home_stadium.json"
OLD=os.path.dirname(H)+"/backup_before_cpbl29_1222/main.patched.bin"
MIA=0x2b
# 隊伍代號 → 球場。沒有自己球場的四隊借用：光芒→馬林魚、國民→金鶯、運動家→巨人、白襪→小熊；日本隊→東京巨蛋(2)
S={0xf5:0xc,0xf6:3,0xf7:8,0xf8:5,0xf9:2,0xfa:9,0xfb:0x1a,0xfc:0x19,0xfd:6,0xfe:0x17,0xff:0x10,0x100:0x11,0x101:0x1d,0x102:0x1c,0x103:0xd,0x104:0x23,0x105:0x20,
0x112:0x16,0x113:0x24,0x114:0xe,0x115:0x18,0x116:0x1f,0x117:0x28,0x118:0x29,0x119:0x22,0x11a:0x12,0x11b:MIA,0x11c:0x2a,0x11d:0x15,0x11e:0x1e,0x11f:0xf,0x120:MIA,
0x121:0xd,0x122:0x12,0x123:0x1b,0x124:0x23,0x125:2,0x126:2,0x1f:2,**{i:MIA for i in range(0x20,0x36)}}
def build(b,o):
    P={};u=lambda a:struct.unpack_from("<I",b,a)[0]
    def put(a,v,w):
        if b[a:a+len(v)]!=v:P[a]=(v,w)
    for T,n in((0x51BFE60,15),(0x51C0040,17),(0x51C0728,6),(0x51C07E8,21)):
        for i in range(n):put(T+32*i+4,struct.pack("<I",S[u(T+32*i)]),f"執行期表 {u(T+32*i):#x}")
    for i in range(61):
        r=0x5ACAE08+i*0x70;put(r+0x58,struct.pack("<I",S[u(r-0x10)]),f"顯示表 {i}")
    # 0x121~0x126 原本一律回傳東京巨蛋 → 改查顯示表（mov w1,w0 / b 0x2662714）
    assert (u(0x26627ec),u(0x26627f0))==(0x52800040,0xd65f03c0);put(0x26627ec,struct.pack("<2I",0x2a0003e1,0x14000000|(0x2662714-0x26627f0>>2)&0x3ffffff),"補充隊伍改查表")
    q=lambda X,a:struct.unpack_from("<Q",X,a)[0];z=lambda X,a:X[a:X.index(b"\0",a)]
    for i in list(range(32))+[57,58]:
        for d in([0,8,0x10,0x18,0x28,0x48] if i<17 else [0x48]):
            a=0x5ACAE08+i*0x70+d;p=q(b,a);assert p==q(o,a)
            if p<0x2ef0000:continue
            A,B=z(o,p),z(b,p)
            if A!=B:
                L=max(len(A),len(B))+1;assert b[p-1]==0 and (len(A)<=len(B) or not any(b[p+len(B):p+len(A)+1])),(i,A.decode(),B.decode())
                put(p,A+bytes(L-len(A)),f"隊名 {B.decode()} → {A.decode()}")
    # 大聯盟 17~31 列的短名原本還是日職隊名 → 指到遊戲裡既有的字串
    N={17:"水手",18:"藍鳥",19:"守護者",20:"釀酒人",21:"響尾蛇",22:"雙城",23:"皇家",24:"老虎",25:"巨人",26:"光芒",27:"紅人",28:"紅雀",29:"海盜",30:"天使",31:"馬林魚",56:"運動家"}
    for i,n in N.items():
        q0=q(b,0x5ACAE08+i*0x70);full=z(b,q0);assert full.decode().endswith(n) or i==25,(i,full.decode());k=q0+len(full)-len(n.encode())   # 借全名的字尾
        if any(a<=k<a+len(v) for a,(v,_) in P.items()):print("字串會被改到",n);continue
        for d in(8,0x10,0x18,0x28):put(0x5ACAE08+i*0x70+d,struct.pack("<Q",k),f"短名 {i} → {n}")
    return P
if __name__=="__main__":
    m=sys.argv[1] if len(sys.argv)>1 else "";b=bytearray(open(F,"rb").read());N=len(b)
    if m=="--revert":P={int(a,16):(bytes.fromhex(x),"還原") for a,x,n in json.load(open(J))}
    else:P=build(bytes(b),open(OLD,"rb").read())
    for a,(v,w) in sorted(P.items()):print(hex(a),b[a:a+len(v)].hex(),"→",v.hex(),w)
    print(len(P),"處")
    if m not in("apply","--revert"):sys.exit()
    if subprocess.run(["pgrep","-f","s2arm-host"],capture_output=True).stdout:sys.exit("模擬器開著，未修改")
    rec=[(hex(a),b[a:a+len(v)].hex(),v.hex()) for a,(v,_) in sorted(P.items())]
    for a,(v,_) in P.items():b[a:a+len(v)]=v
    bk=F+f".bak_before_home_stadium_{int(time.time())}";shutil.copy2(F,bk)
    if m=="apply":json.dump(rec,open(J,"w"))
    open(F+".tmp","wb").write(b);shutil.copymode(F,F+".tmp");os.replace(F+".tmp",F);c=open(F,"rb").read();assert c==bytes(b) and len(c)==N
    print("OK 備份",bk,"MD5",hashlib.md5(c).hexdigest())
