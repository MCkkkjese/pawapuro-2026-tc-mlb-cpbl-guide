#!/usr/bin/env python3
"""把 mod 版本號畫在標題畫面右下角（版權文字上方）。只改 TOP_TITLE.CHK 的背景圖，不動主程式。
每次都從原版 romfs 的乾淨圖重畫，不會疊字。
用法：stamp_version.py <版本> "<這版改了什麼>"          只做預覽圖 重做實況野球/標題版本號_預覽.png
      stamp_version.py <版本> "<這版改了什麼>" apply    寫入遊戲（要先關模擬器），讀回比對，並記到 版本紀錄.txt
第一次會在 RES10.RDB 尾端保留 2 MiB 固定位置，之後都覆寫同一格，檔案不會越來越大。"""
import sys,os,struct,time,shutil,zlib,subprocess,json
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
import numpy as np
from PIL import Image,ImageDraw
import rdblib,txlib,imgtext,apply_tiers_roles_2026 as T
K="TOP_TITLE.CHK";RR=os.path.dirname(H);P=T.MOD_DIR+"/RES00.RDI";B=T.MOD_DIR+"/RES10.RDB";LIM=5*2**30
SLOT=2*2**20;REC=H+"/stamp_slot.json";LOG=RR+"/版本紀錄.txt";PREV=RR+"/標題版本號_預覽.png";KEY=rdblib.RDI_KEY^rdblib.generate_key(K)
BOX=(1300,944,1840,994)     # 允許變動的範圍；螢幕座標等於貼圖座標（1920 寬）
def render(ver):
    base=H+'/TOP_TITLE_繁中底.chk'   # 有繁中底圖（ゲームスタート等已改字）就用它，否則用原版
    body=open(base,'rb').read() if os.path.exists(base) else rdblib.RdiIndex().read_chk(K)[1]
    t,o=txlib.locate(body)[1]
    assert (t["w"],t["h"],t["blob"])==(2048,1024,2048*1024*4),t
    raw=body[o:o+t["blob"]];lin=txlib.unswizzle(raw,8192,1024,1<<t["bh"]);assert txlib.swizzle(lin,8192,1024,1<<t["bh"],len(raw))==raw
    a=lin.reshape(1024,2048,4).copy();im=Image.fromarray(a);s=f"MOD {ver}  {time.strftime('%Y-%m-%d')}"
    lay=Image.new("RGBA",im.size,(255,255,255,0));d=ImageDraw.Draw(lay);f=imgtext.font(32)
    d.text((1824,970),s,font=f,anchor="rm",fill=(70,70,78,255),stroke_width=4,stroke_fill=(255,255,255,255))
    n=np.array(Image.alpha_composite(im,lay));df=(n!=a).any(2);ys,xs=np.where(df)
    assert len(xs) and xs.min()>=BOX[0] and xs.max()<BOX[2] and ys.min()>=BOX[1] and ys.max()<BOX[3],"字超出範圍，版本號太長"
    new=body[:o]+txlib.swizzle(n.reshape(1024,8192),8192,1024,1<<t["bh"],len(raw))+body[o+len(raw):];assert len(new)==len(body)
    Image.fromarray(n[:,:1920]).convert("RGB").save(PREV);return s,new
def load():
    raw=bytearray(rdblib.crypt_bytes(open(P,"rb").read(),rdblib.RDI_KEY));f,e,n=T.parse_rdi_layout(raw);return raw,f,e,n
def main(ver,note,ap):
    s,body=render(ver);comp=zlib.compress(body,9);print("畫面文字：",s,"｜壓縮後",len(comp),"｜預覽",PREV)
    data=len(comp)+32;data+=-data%4;assert data<=SLOT
    if not ap:return
    if subprocess.run(["pgrep","-f","s2arm-host"],capture_output=True).returncode==0:sys.exit("模擬器還開著，請先關閉遊戲再安裝。")
    with open(B,"rb") as h:sh=struct.unpack_from("<I",rdblib.crypt_bytes(h.read(32),rdblib.RDI_KEY),0x1c)[0]&31
    if sh!=9:sys.exit(f"RES10 開頭被蓋掉（次方值 {sh}，應為 9），遊戲會一開就閃退，先還原開頭再安裝")
    raw,f,e,n=load();old=bytes(raw);at=e+n[K]*9;cur,dsz,flg=struct.unpack_from("<IIB",raw,at);assert flg==0x20 and dsz==(len(body)+3)&~3
    rec=json.load(open(REC)) if os.path.exists(REC) else {};sec=None
    if rec.get("sector") is not None and cur==rdblib.RES10_SECTOR_BASE+rec["sector"]:
        sec=rec["sector"];end=sec+SLOT//512
        for k,i in n.items():
            v,_,g=struct.unpack_from("<IIB",raw,e+i*9)
            if k!=K and g in(0,0x20) and v>=rdblib.RES10_SECTOR_BASE:assert not sec<=v-rdblib.RES10_SECTOR_BASE<end,("保留格被佔用",k)
        assert os.path.getsize(B)>=end*512
    else:assert os.path.getsize(B)+SLOT+512<LIM,"超過 5 GiB 安全線"
    bk=P+f".bak_before_stamp_{int(time.time())}";shutil.copy2(P,bk);print("RDI 備份",bk)
    with open(B,"r+b") as h:
        if sec is None:h.seek(0,2);c=h.tell();h.write(b"\0"*(-c%512));sec=(c+511)//512
        hd=bytearray(32);hd[:len(K)]=K.encode();struct.pack_into("<II",hd,0x18,len(comp),sec);z=bytes(hd)+comp;z+=b"\0"*(-len(z)%4)
        h.seek(sec*512);h.write(rdblib.crypt_bytes(z,KEY)+b"\0"*(SLOT-len(z)));h.flush();os.fsync(h.fileno())
    json.dump({"sector":sec,"size":SLOT},open(REC,"w"))
    struct.pack_into("<IIB",raw,at,rdblib.RES10_SECTOR_BASE+sec,dsz,0x20)
    open(P+".tmp","wb").write(rdblib.crypt_bytes(bytes(raw),rdblib.RDI_KEY));os.replace(P+".tmp",P)
    chk,_,_,_=load();assert chk[:at]==old[:at] and chk[at+9:]==old[at+9:];v=struct.unpack_from("<I",chk,at)[0]-rdblib.RES10_SECTOR_BASE
    with open(B,"rb") as h:h.seek(v*512);z=rdblib.crypt_bytes(h.read(data),KEY)
    cs=struct.unpack_from("<I",z,0x18)[0];assert zlib.decompress(z[32:32+cs])==body
    with open(LOG,"a") as h:h.write(f"{ver}　{time.strftime('%Y-%m-%d %H:%M')}　{note}\n")
    print("讀回一致；索引只變動",K,"一筆；RDB",os.path.getsize(B),"；已記到",LOG)
if len(sys.argv)<3:sys.exit(__doc__)
main(sys.argv[1],sys.argv[2],sys.argv[3:]==["apply"])
