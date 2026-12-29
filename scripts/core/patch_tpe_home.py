"""中華台北預設主場 → 馬林魚球場 loanDepot park（0x2B，WBC 決賽場地）。--revert 還原成 0x0E。
對戰設定（0x1F0F238）讀顯示表 0x5ACAE08+列*0x70+0x58；WBC 隊伍表（0x51C07E8）原本就已是 0x2B。"""
import os,shutil,struct,subprocess,sys,time
F="/Volumes/威中Mac/本地switch/games/2026-2027/image/mac/main.patched.bin"
if subprocess.run(["pgrep","-f","s2arm-host"],capture_output=True).stdout:sys.exit("模擬器開著，未修改")
old,new=(0x2B,0x0E) if "--revert" in sys.argv else (0x0E,0x2B)
b=bytearray(open(F,"rb").read());N=len(b)
for i in (34,54):
    r=0x5ACAE08+i*0x70;n=struct.unpack_from("<Q",b,r)[0]
    if b[n:n+13]!="中華台北".encode()+b"\0":sys.exit(f"第 {i} 列不是中華台北，未修改")
    if struct.unpack_from("<I",b,r+0x58)[0]!=old:sys.exit(f"第 {i} 列現值不符，未修改")
    struct.pack_into("<I",b,r+0x58,new)
bk=F+f".bak_before_tpe_home_{int(time.time())}";shutil.copy2(F,bk)
open(F+".tmp","wb").write(b);shutil.copymode(F,F+".tmp");os.replace(F+".tmp",F)
a=open(bk,"rb").read();c=open(F,"rb").read();d=[hex(i) for i in range(0x5ACAE00,0x5ACC900) if a[i]!=c[i]]
assert c==bytes(b) and len(c)==N and sum(a[i:i+4096]!=c[i:i+4096] for i in range(0,N,4096))<=2 and len(d)==2
print("OK 只改",d,"備份",bk)
