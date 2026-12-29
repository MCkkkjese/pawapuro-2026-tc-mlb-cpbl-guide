"""對戰模式選隊後的視窗：游標預設停在「後攻」與「採DH制」（仍可改選）。--revert 可還原。"""
import os,shutil,struct,sys,time
F="/Volumes/威中Mac/本地switch/games/2026-2027/image/mac/main.patched.bin"
S=[(0x26583F4,0x39407E8D,0x5280002D),   # ldrb w13,[x20,#0x1f] → mov w13,#1（1=後攻）
   (0x2658350,0x39408288,0x52800028),   # ldrb w8,[x20,#0x20]  → mov w8,#1（採DH）
   (0x2658354,0x34000E48,0x140000BC)]   # cbz w8,0x265851c     → b 0x2658644
rev="--revert" in sys.argv
b=bytearray(open(F,"rb").read())
for a,o,n in S:
    if rev:o,n=n,o
    c=struct.unpack_from("<I",b,a)[0]
    if c!=o: sys.exit(f"{a:#x} 現值 {c:#x} ≠ 預期 {o:#x}，未修改")
    struct.pack_into("<I",b,a,n)
bk=F+f".bak_before_default_home_dh_{int(time.time())}"
shutil.copy2(F,bk);open(F+".tmp","wb").write(b);shutil.copymode(F,F+".tmp");os.replace(F+".tmp",F);print("OK 備份:",bk)
