#!/usr/bin/env python3
"""把非 MLB 槽的原版球場全部指回原廠檔（只改 RDI 指標，不寫 RDB、不壓縮），並把沛可觀眾搬到 SPECTKK。
用法：python3 restore_npb_stadiums_1222.py        只列出
      python3 restore_npb_stadiums_1222.py apply  備份 RDI 後套用"""
import sys,os,re,struct,time,shutil,zlib,subprocess
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import rdblib,apply_tiers_roles_2026 as T
D=T.MOD_DIR;P=D+"/RES00.RDI";B=D+"/RES10.RDB"
STEMS="AQUA CHIBA CROWN ERICA HEATH HOKKAIDO KENAF MIYAGI NAGOYA NAMBA NISHINOMIYA NUTMEG PFONE3 SALVIA SEIBU RADISH KOSHIEN HIROSHIMA JINGU TOKYO YOKOHAMA OSAKA".split()
PAT=re.compile(r"^(GDS|[DNC])(%s)[MT]?\.CHK$"%"|".join(STEMS))
SP={"SPECTSV.CHK","SPECTKS.CHK"}
def main(ap):
    v=rdblib.RdiIndex();raw=bytearray(rdblib.crypt_bytes(open(P,"rb").read(),rdblib.RDI_KEY));f,e,n=T.parse_rdi_layout(raw)
    ent=lambda k:struct.unpack_from("<IIB",raw,e+n[k]*9)
    van=lambda k:tuple(v.entries[v.name_to_idx[k]])
    def body(k):
        val,sz,fl=ent(k);key=rdblib.RDI_KEY^rdblib.generate_key(k)
        with open(B,"rb") as h:
            h.seek((val-rdblib.RES10_SECTOR_BASE)*512);cs=struct.unpack_from("<I",rdblib.crypt_bytes(h.read(32),key),0x18)[0]
            h.seek((val-rdblib.RES10_SECTOR_BASE)*512);m=32+cs;m+=-m%4;return rdblib.crypt_bytes(h.read(m),key)[32:32+cs]
    # 原廠 RES10 內容必須還在 mod RES10 的開頭
    with open(rdblib.ROMFS_STD,"rb") as a,open(B,"rb") as b:
        a.seek(rdblib.RDB1_OFF);left=rdblib.RDB1_SIZE
        while left:
            x=a.read(min(left,1<<23));assert x==b.read(len(x)),"RES10 開頭已不是原廠內容";left-=len(x)
    todo=[k for k in v.names if (PAT.match(k) or k in SP) and ent(k)!=van(k)]
    print(len(todo),"個檔要指回原廠：",*todo)
    if not ap:return
    assert subprocess.run(["pgrep","-f","s2arm-host"],capture_output=True).returncode,"模擬器還開著"
    shutil.copy2(P,P+f".bak_before_npbrestore_{int(time.time())}")
    if "SPECTKS.CHK" in todo:      # 沛可觀眾（誤寫在甲子園檔）→ 河川敷 SPECTKK
        comp=body("SPECTKS.CHK");x=zlib.decompress(comp);k="SPECTKK.CHK";fl=ent(k)[2];assert fl==0x20
        with open(B,"r+b") as h:
            h.seek(0,2);c=h.tell();h.write(b"\0"*(-c%512));s=(c+511)//512
            hd=bytearray(32);hd[:len(k)]=k.encode();struct.pack_into("<II",hd,0x18,len(comp),s)
            z=bytes(hd)+comp;z+=b"\0"*(-len(z)%4);h.write(rdblib.crypt_bytes(z,rdblib.RDI_KEY^rdblib.generate_key(k)));h.write(b"\0"*(-len(z)%512))
        struct.pack_into("<IIB",raw,e+n[k]*9,rdblib.RES10_SECTOR_BASE+s,(len(x)+3)&~3,fl)
    for k in todo:struct.pack_into("<IIB",raw,e+n[k]*9,*van(k))
    open(P+".tmp","wb").write(rdblib.crypt_bytes(bytes(raw),rdblib.RDI_KEY));os.replace(P+".tmp",P);print("已套用")
main(sys.argv[1:]==["apply"])
