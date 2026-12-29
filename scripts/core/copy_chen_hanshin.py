#!/usr/bin/env python3
"""把中華隊（SEN_WBC 第 63 格）的陳威中整份複製到阪神（SEN_MAIN 第 213 格）。
保留阪神那格的 +0x108..+0x12D（球員編號、隊伍、名單位置、背號、出生資料）。預設試跑，--install 才寫入。"""
import os,sys,time,shutil,struct,subprocess
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import apply_tiers_roles_2026 as T,rdblib
load=lambda:bytearray(rdblib.crypt_bytes(open(T.MOD_RDI,"rb").read(),rdblib.RDI_KEY))
dec=load();old=bytes(dec);fc,eo,n=T.parse_rdi_layout(dec)
H,M=T.read_chk_rdb(dec,n,eo,"SEN_MAIN.CHK");W=T.read_chk_rdb(dec,n,eo,"SEN_WBC.CHK")[1]
a=32+213*524;b=32+63*524;h=M[a:a+524];w=W[b:b+524]
for r,t in((h,600),(w,2082)):assert r[:84].split(b"\0")[0].decode()=="陳威中" and struct.unpack_from("<H",r,0x11A)[0]==t
x=w[:0x108]+h[0x108:0x12E]+w[0x12E:];assert len(x)==524 and x[0x118]&127==27 and x[0x11E]==w[0x11E]
assert x[0x161]==0 and all(x[q]!=0 for q in T.PITCH_SLOTS)
new=M[:a]+x+M[a+524:];df=[i-a for i in range(len(M)) if M[i]!=new[i]];assert df and 0<=min(df) and max(df)<524
print("變動",len(df),"bytes：",[hex(i) for i in df])
if "--install" not in sys.argv:sys.exit("試跑，沒有寫入")
if subprocess.run(["pgrep","-f","s2arm-host"],capture_output=True).returncode==0:sys.exit("模擬器還開著")
bk=T.MOD_RDI+f".bak_before_chen_{int(time.time())}";shutil.copy2(T.MOD_RDI,bk);print("RDI 備份",bk)
T.write_chks_to_mod(dec,n,eo,{"SEN_MAIN.CHK":(H,new)})
t=T.MOD_RDI+".tmp";open(t,"wb").write(rdblib.crypt_bytes(bytes(dec),rdblib.RDI_KEY));os.replace(t,T.MOD_RDI)
d=load();f2,e2,n2=T.parse_rdi_layout(d);assert T.read_chk_rdb(d,n2,e2,"SEN_MAIN.CHK")[1]==new
p=eo+n["SEN_MAIN.CHK"]*9;assert d[:p]==old[:p] and d[p+9:]==old[p+9:]
print("讀回一致，索引只變動 SEN_MAIN 一筆；overflow",T.check_overflow(d,f2,e2),"；RDB",os.path.getsize(T.MOD_RDB))
