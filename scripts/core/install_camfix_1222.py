#!/usr/bin/env python3
"""把鏡頭淨空後的 15 座 MLB 球場檔（D/N/SPECT）附加到 mod 的 RES10.RDB，並更新 RDI。不壓縮、不縮圖。
用法：install_camfix_1222.py <資料夾>          只檢查並列出
      install_camfix_1222.py <資料夾> apply    備份 RDI 後安裝，並逐檔讀回比對"""
import sys,os,struct,time,shutil,zlib,subprocess
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import rdblib,apply_tiers_roles_2026 as T
D=T.MOD_DIR;P=D+"/RES00.RDI";B=D+"/RES10.RDB";LIM=5*2**30
STEM="KOBE KURASHIKI MATSUYAMA IRIS UNIV PFONE1 PFONE2 SCHOOL KASENJIKI DECK MALL BLUE SHIMIN AZUMA PFONE4".split()
SUF="KB KR MT IR UN P1 P2 SL KK DK ML BL SH AZ P4".split()
OK={f"{p}{s}.CHK" for p in "DNC" for s in STEM}|{f"SPECT{s}.CHK" for s in SUF}
def main(src,ap):
    fs=sorted(f for f in os.listdir(src) if f.endswith(".CHK"));assert fs and set(fs)<=OK,set(fs)-OK
    raw=bytearray(rdblib.crypt_bytes(open(P,"rb").read(),rdblib.RDI_KEY));f,e,n=T.parse_rdi_layout(raw)
    ent=lambda k:struct.unpack_from("<IIB",raw,e+n[k]*9)
    body={k:open(os.path.join(src,k),"rb").read() for k in fs}
    for k in fs:assert ent(k)[2]==0x20,(k,ent(k))
    with ThreadPoolExecutor(6) as x:comp=dict(zip(fs,x.map(lambda k:zlib.compress(body[k],6),fs)))   # 遊戲本來就用的 zlib 容器（無損）
    add=sum(len(c)+544 for c in comp.values());now=os.path.getsize(B);print(len(fs),"檔，RDB",now,"→ 約",now+add);assert now+add<LIM,"超過 5 GiB 安全線"
    if not ap:return
    assert subprocess.run(["pgrep","-f","s2arm-host"],capture_output=True).returncode,"模擬器還開著"
    bk=P+f".bak_before_camfix_{int(time.time())}";shutil.copy2(P,bk);print("RDI 備份",bk)
    with open(B,"r+b") as h:
        h.seek(0,2)
        for k in fs:
            c=h.tell();h.write(b"\0"*(-c%512));s=(c+511)//512
            hd=bytearray(32);hd[:len(k)]=k.encode();struct.pack_into("<II",hd,0x18,len(comp[k]),s)
            z=bytes(hd)+comp[k];z+=b"\0"*(-len(z)%4);h.write(rdblib.crypt_bytes(z,rdblib.RDI_KEY^rdblib.generate_key(k)));h.write(b"\0"*(-len(z)%512))
            struct.pack_into("<IIB",raw,e+n[k]*9,rdblib.RES10_SECTOR_BASE+s,(len(body[k])+3)&~3,0x20)
    open(P+".tmp","wb").write(rdblib.crypt_bytes(bytes(raw),rdblib.RDI_KEY));os.replace(P+".tmp",P)
    raw[:]=rdblib.crypt_bytes(open(P,"rb").read(),rdblib.RDI_KEY)
    for k in fs:
        v=ent(k)[0];key=rdblib.RDI_KEY^rdblib.generate_key(k)
        with open(B,"rb") as h:
            o=(v-rdblib.RES10_SECTOR_BASE)*512;h.seek(o);cs=struct.unpack_from("<I",rdblib.crypt_bytes(h.read(32),key),0x18)[0];h.seek(o);m=32+cs;m+=-m%4
            assert zlib.decompress(rdblib.crypt_bytes(h.read(m),key)[32:32+cs])==body[k],k
    print("讀回全部一致",len(fs),"檔；RDB",os.path.getsize(B))
main(sys.argv[1],sys.argv[2:]==["apply"])
