#!/usr/bin/env python3
"""把名單需要、但字型沒有的漢字，換進罕用日文漢字的字格（碼位表重新排序，名字保留真正的字）。--install 才寫入"""
import sys,os,struct,shutil,time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import apply_tiers_roles_2026 as T,rdblib
import font_patch
from PIL import ImageFont
def vk(b,p,c):
    """最高位為 1 的是異體字指標：低位是相對字型開頭的位移，指向 (基本字, ...)"""
    if not c&0x80000000:return c
    o=p+(c&0x7fffffff);v=struct.unpack_from("<8I",b,o)
    q=[x for x in v if 0x4E00<=x<=0x9FFF];return q[0] if q else -1
def main(need):
    dec=bytearray(rdblib.crypt_bytes(open(T.MOD_RDI,"rb").read(),rdblib.RDI_KEY));fc,eo,n2i=T.parse_rdi_layout(dec)
    src={f:T.read_chk_rdb(dec,n2i,eo,f) for f in("COMMON_FONT.CHK","G2D_FONT.CHK")}
    use=open(T.PROTECTED_FILES[0],"rb").read()
    for c in ("SEN_SCS.CHK","SEN_OB.CHK","SEN_JPN.CHK"):use+=T.read_chk_rdb(dec,n2i,eo,c)[1]
    sets=[]
    for f,(h,b) in src.items():
        p=0
        while (p:=b.find(b"UNCDFONT",p))>=0:
            n=struct.unpack_from("<I",b,p+16)[0];L=[struct.unpack_from("<I",b,p+32+k*12)[0] for k in range(n)];K=[vk(b,p,c) for c in L];assert K==sorted(K),"排序不符";sets.append(set(L));p+=8
    need=[c for c in need if any(ord(c) not in s for s in sets)];common={c for c in set.intersection(*sets) if 0x4E00<=c<=0x9FFF}
    def lvl2(c):
        try:e=c.encode("euc_jp");return len(e)==2 and e[0]>=0xD8
        except Exception:return False
    bad=set(font_patch.get_big5_l1_set())|set(font_patch.CORE_TC_CHARS)|set(font_patch.PROTECTED_JP_NAME_KANJI)
    def big5(c):
        try:c.encode("big5");return True
        except Exception:return False
    don=[c for c in map(chr,sorted(common,reverse=True)) if 0x4E00<=ord(c)<=0x9FFF and lvl2(c) and c not in bad and not big5(c) and c.encode() not in use][:len(need)]
    if len(don)<len(need):don+= [c for c in map(chr,sorted(common,reverse=True)) if 0x4E00<=ord(c)<=0x9FFF and lvl2(c) and c not in bad and c not in don and c.encode() not in use][:len(need)-len(don)]
    assert len(don)==len(need);print("新增",need,"借用",don);out={}
    for f,(h,b) in src.items():
        b=bytearray(b);p=0
        while (p:=b.find(b"UNCDFONT",p))>=0:
            n,w,hh=struct.unpack_from("<III",b,p+16);R=[struct.unpack_from("<III",b,p+32+k*12) for k in range(n)];d={r[0]:r for r in R}
            font=ImageFont.truetype(font_patch.FONT_TTC,{56:46,50:41,44:36}[w]);have=set(d)
            for c,x in zip(need,don):
                if ord(c) in have:continue
                _,o,m=d.pop(ord(x));g=font_patch.render_4bpp_glyph(c,w,hh,font);assert len(g)==w*hh//2;b[p+o:p+o+len(g)]=g;d[ord(c)]=(ord(c),o,w<<8)
            assert len(d)==n
            for k,q in enumerate(sorted(d,key=lambda c:vk(b,p,c))):struct.pack_into("<III",b,p+32+k*12,*d[q])
            p+=8
        out[f]=(h,bytes(b))
    if "--install" not in sys.argv:print("試跑");return
    shutil.copy2(T.MOD_RDI,T.MOD_RDI+f".bak_before_fontv3_{int(time.time())}")
    T.write_chks_to_mod(dec,n2i,eo,out);t=T.MOD_RDI+".tmp";open(t,"wb").write(rdblib.crypt_bytes(bytes(dec),rdblib.RDI_KEY));os.replace(t,T.MOD_RDI)
    d2=rdblib.crypt_bytes(open(T.MOD_RDI,"rb").read(),rdblib.RDI_KEY);f2,e2,n2=T.parse_rdi_layout(d2)
    for c in out:assert T.read_chk_rdb(d2,n2,e2,c)[1]==out[c][1]
    print("字型寫入並讀回一致, overflow",T.check_overflow(d2,f2,e2))
main(next((a for a in sys.argv[1:] if not a.startswith("--")),"璋昕煊栚璟"))
