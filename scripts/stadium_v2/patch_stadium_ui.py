#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
patch_stadium_ui.py — 把選擇球場頁面的：
  1) ORG_STD.CHK (512x256 BC1/fmt=32 按鈕縮圖)
  2) CMP_BG_STXX.CHK (2048x1024 BC7 日間大預覽圖)
  3) CMP_BG_SNXX.CHK (2048x1024 BC7 夜間大預覽圖，若存在)
  4) ST_NAME_XX.CHK (1024x64 BC7 開賽球場名稱字條)
全部換成真正的 15 座 MLB 球場實景圖與中文名稱！

用法：
  python3 patch_stadium_ui.py build   → 產生 UI 預覽與 .CHK 到 verify/ui_patch_out/
  python3 patch_stadium_ui.py install → 備份 RDI、關閉 s2arm-host、寫入 mod 的 RES10.RDB + RES00.RDI 並回讀驗證
"""
import os, sys, struct, zlib, time, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance

sys.path.insert(0, "/Volumes/威中Mac/Switch模擬器相關/拆包遊戲/pawapuro2026/work")
sys.path.insert(0, "/Volumes/威中Mac/Switch模擬器相關/重做實況野球/libs")
import build_cpbl_mod, cpbl_assets, txlib, rdblib, etcpak

HERE = os.path.dirname(os.path.abspath(__file__))
OVERVIEW = os.path.join(HERE, "verify", "精選16座總覽")
FINAL_DIR = os.path.join(HERE, "verify", "1220_final")
TOUR_DIR = os.path.join(HERE, "verify", "1220_tour")
OUT = os.path.join(HERE, "verify", "ui_patch_out")
MOD_CDVD = "/Volumes/威中Mac/本地switch/games/2026-2027/mods/S2Arm_Stadium_Mod/romfs/cdvdroot"
FONT_PATH = "/System/Library/Fonts/STHeiti Medium.ttc"

# (ST編號, 顯示名稱, 優先圖片清單)
# 編號皆已從 all_st_names.png 逐一核對確認！
MLB_MAP = [
    ("06", "波士頓芬威球場",     [os.path.join(FINAL_DIR, "fenway_fix_14_bat.png"), os.path.join(OVERVIEW, "01_波士頓芬威.jpg")]),
    ("27", "紐約洋基球場",       [os.path.join(OVERVIEW, "02_紐約洋基.jpg")]),
    ("28", "洛杉磯道奇球場",     [os.path.join(TOUR_DIR, "s01_dodger.png"), os.path.join(OVERVIEW, "03_洛杉磯道奇.jpg")]),
    ("38", "芝加哥瑞格利球場",   [os.path.join(OVERVIEW, "04_芝加哥瑞格利_名字錯.jpg")]),
    ("18", "舊金山甲骨文球場",   [os.path.join(FINAL_DIR, "live_02_oracle.png"), os.path.join(OVERVIEW, "05_舊金山甲骨文_計分板白.jpg")]),
    ("30", "亞特蘭大勇士球場",   [os.path.join(OVERVIEW, "06_亞特蘭大Truist.jpg")]),
    ("31", "費城市民銀行球場",   [os.path.join(OVERVIEW, "07_費城市民銀行.jpg")]),
    ("17", "紐約花旗球場",       [os.path.join(FINAL_DIR, "live_03_citi_bat.png"), os.path.join(OVERVIEW, "08_紐約花旗.jpg")]),
    ("16", "聖地牙哥沛可球場",   [os.path.join(OVERVIEW, "09_聖地牙哥沛可.jpg")]),
    ("24", "西雅圖 T-Mobile Park", [os.path.join(OVERVIEW, "10_西雅圖TMobile.jpg")]),
    ("25", "休士頓美粒果球場",   [os.path.join(OVERVIEW, "11_休士頓美粒果_閃退已修.jpg")]),
    ("15", "洛杉磯天使球場",     [os.path.join(OVERVIEW, "12_安那罕天使.jpg")]),
    ("13", "巴爾的摩金鶯球場",   [os.path.join(OVERVIEW, "13_巴爾的摩金鶯.jpg")]),
    ("29", "丹佛庫爾斯球場",     [os.path.join(OVERVIEW, "14_丹佛庫爾斯.jpg")]),
    ("33", "亞利桑那大通球場",   [os.path.join(OVERVIEW, "15_亞利桑那大通_夜.jpg")]),
]


def load_crop_bg(paths, tw, th, night=False):
    p = next((x for x in paths if os.path.exists(x)), None)
    assert p, f"找不到圖片: {paths}"
    im = Image.open(p).convert("RGB")
    # 如果是整張 macOS 螢幕截圖，自動裁切出遊戲視窗本體區域（避開標題列與 Antigravity 視窗邊緣）
    w, h = im.size
    if w >= 2000 and h >= 1400 and ("fenway_fix" in p or "s01_dodger" in p or "live_02" in p or "live_03" in p):
        # 遊戲視窗大約位於 x: 6.5%~93.5%, y: 9.5%~84.5%
        im = im.crop((int(w * 0.068), int(h * 0.098), int(w * 0.932), int(h * 0.840)))
        # 進一步略微裁掉下方 UI 血條感較重的部分或保留完整視野
        cw, ch = im.size
        im = im.crop((0, 0, cw, int(ch * 0.92)))
    # 等比例置中裁切填滿 (tw, th)
    sw, sh = im.size
    target_ar = tw / th
    src_ar = sw / sh
    if src_ar > target_ar:
        nw = int(sh * target_ar)
        x0 = (sw - nw) // 2
        im = im.crop((x0, 0, x0 + nw, sh))
    else:
        nh = int(sw / target_ar)
        y0 = max(0, int((sh - nh) * 0.25))  # 略微偏上，保留外野看台與天空
        im = im.crop((0, y0, sw, y0 + nh))
    im = im.resize((tw, th), Image.Resampling.LANCZOS)
    if night:
        im = ImageEnhance.Brightness(im).enhance(0.58)
        arr = np.asarray(im, np.float32)
        arr[:, :, 0] *= 0.85
        arr[:, :, 1] *= 0.92
        arr[:, :, 2] = np.clip(arr[:, :, 2] * 1.15, 0, 255)
        im = Image.fromarray(arr.astype(np.uint8), "RGB")
    return im.convert("RGBA")


def encode_bc1_swizzle(rgba_arr, t):
    """把 RGBA numpy array (H, W, 4) 編碼成 Switch Tegra block-linear BC1 (fmt=32, 8 bytes/block)。"""
    raw = etcpak.compress_bc1(np.ascontiguousarray(rgba_arr).tobytes(), t["w"], t["h"])
    wb = ((t["w"] + 3) // 4) * 8
    hb = (t["h"] + 3) // 4
    lin = np.frombuffer(raw, np.uint8).reshape(hb, wb)
    swz = txlib.swizzle(lin, wb, hb, 1 << t.get("bh", 3), t["blob"])
    if len(swz) < t["blob"]:
        swz += b"\x00" * (t["blob"] - len(swz))
    return swz[:t["blob"]]


def make_st_name_img(text, w=1024, h=64):
    """繪製透明底、白字厚黑邊的球場名稱字條（符合原版 ST_NAME_XX.CHK 風格）。"""
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    fsize = 44
    font = ImageFont.truetype(FONT_PATH, fsize)
    while True:
        bb = draw.textbbox((0, 0), text, font=font, stroke_width=5)
        if bb[2] - bb[0] <= w - 40 or fsize <= 24:
            break
        fsize -= 2
        font = ImageFont.truetype(FONT_PATH, fsize)
    bb = draw.textbbox((0, 0), text, font=font, stroke_width=5)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    x = (w - tw) // 2 - bb[0]
    y = (h - th) // 2 - bb[1]
    # 陰影
    draw.text((x + 3, y + 3), text, font=font, fill=(0, 0, 0, 170), stroke_width=5, stroke_fill=(0, 0, 0, 170))
    # 白字＋厚黑描邊
    draw.text((x, y), text, font=font, fill=(255, 255, 255, 255), stroke_width=4, stroke_fill=(15, 20, 35, 255))
    return img


def build():
    os.makedirs(OUT, exist_ok=True)
    rdi = build_cpbl_mod.RepackRdiIndex()
    have = set(rdi.names)

    # 1) ORG_STD.CHK (512x256 BC1 選擇球場按鈕縮圖)
    _, org_raw = rdi.read_chk("ORG_STD.CHK")
    org_buf = bytearray(org_raw)
    org_loc = txlib.locate(org_raw)
    by_code = {code: (name, paths) for code, name, paths in MLB_MAP}
    n_org = 0
    for t, off in org_loc:
        nm = t["name"]
        for code, (dname, paths) in by_code.items():
            if f"st_{code}." in nm:
                im = load_crop_bg(paths, t["w"], t["h"], night=False)
                enc = encode_bc1_swizzle(np.asarray(im, np.uint8), t)
                assert len(enc) == t["blob"], (nm, len(enc), t["blob"])
                org_buf[off:off + t["blob"]] = enc
                n_org += 1
                print(f"  [ORG_STD] st_{code} -> {dname}")
                break
    open(os.path.join(OUT, "ORG_STD.CHK"), "wb").write(org_buf)
    print(f"ORG_STD.CHK patched {n_org}/15 thumbnails")

    # 2) CMP_BG_STXX.CHK / CMP_BG_SNXX.CHK / ST_NAME_XX.CHK
    n_st = n_sn = n_nm = 0
    for code, dname, paths in MLB_MAP:
        # 日間大預覽
        fn_st = f"CMP_BG_ST{code}.CHK"
        if fn_st in have:
            _, raw = rdi.read_chk(fn_st)
            buf = bytearray(raw)
            t, off = txlib.locate(raw)[0]
            im = load_crop_bg(paths, t["w"], t["h"], night=False)
            enc = cpbl_assets.encode_bc7_swizzle(np.asarray(im, np.uint8), t, orig_body=raw)
            assert len(enc) == t["blob"]
            buf[off:off + t["blob"]] = enc
            open(os.path.join(OUT, fn_st), "wb").write(buf)
            n_st += 1
        # 夜間大預覽
        fn_sn = f"CMP_BG_SN{code}.CHK"
        if fn_sn in have:
            _, raw = rdi.read_chk(fn_sn)
            buf = bytearray(raw)
            t, off = txlib.locate(raw)[0]
            im = load_crop_bg(paths, t["w"], t["h"], night=True)
            enc = cpbl_assets.encode_bc7_swizzle(np.asarray(im, np.uint8), t, orig_body=raw)
            assert len(enc) == t["blob"]
            buf[off:off + t["blob"]] = enc
            open(os.path.join(OUT, fn_sn), "wb").write(buf)
            n_sn += 1
        # 開賽右下角球場名稱字條
        fn_nm = f"ST_NAME_{code}.CHK"
        if fn_nm in have:
            _, raw = rdi.read_chk(fn_nm)
            buf = bytearray(raw)
            t, off = txlib.locate(raw)[0]
            im = make_st_name_img(dname, t["w"], t["h"])
            enc = cpbl_assets.encode_bc7_swizzle(np.asarray(im, np.uint8), t, orig_body=raw)
            assert len(enc) == t["blob"]
            buf[off:off + t["blob"]] = enc
            open(os.path.join(OUT, fn_nm), "wb").write(buf)
            n_nm += 1
    print(f"build OK: ORG_STD={n_org}, CMP_BG_ST={n_st}, CMP_BG_SN={n_sn}, ST_NAME={n_nm}")


def install():
    rdi_p = os.path.join(MOD_CDVD, "RES00.RDI")
    rdb_p = os.path.join(MOD_CDVD, "RES10.RDB")
    bk = os.path.join(HERE, "backup_mod_" + time.strftime("%Y%m%d_%H%M%S") + "_pre_ui")
    os.makedirs(bk, exist_ok=True)
    shutil.copy2(rdi_p, bk)
    print("RDI backup ->", bk)

    dec = bytearray(rdblib.crypt_bytes(open(rdi_p, "rb").read(), rdblib.RDI_KEY))
    flag3, fcnt = struct.unpack_from("<II", dec, 12)
    t2 = struct.unpack_from("<I", dec, 36)[0]
    noo = 48 + (16 if flag3 == 2 else 8)
    no = struct.unpack_from(f"<{fcnt}I", dec, noo)
    eo = noo + fcnt * 4
    nb = eo + fcnt * 9 + t2 * 8
    names = [dec[nb + o:dec.index(b"\0", nb + o)].decode() for o in no]
    idx_of = {n: i for i, n in enumerate(names)}
    B = rdblib.RES10_SECTOR_BASE

    files = sorted([f for f in os.listdir(OUT) if f.endswith(".CHK")])
    with open(rdb_p, "r+b") as f:
        f.seek(0, os.SEEK_END)
        for fn in files:
            body = open(os.path.join(OUT, fn), "rb").read()
            i = idx_of[fn]; e = eo + i * 9
            _, _, flg = struct.unpack_from("<IIB", dec, e)
            cur = f.tell(); pad = (-cur) % 0x200
            f.write(b"\0" * pad); cur += pad
            ls = cur // 0x200
            h = bytearray(32); nm = fn.encode()[:23]; h[:len(nm)] = nm
            comp = zlib.compress(body, 6) if flg == 0x20 else body
            struct.pack_into("<II", h, 0x18, len(comp), ls)
            slot = bytes(h) + comp
            slot += b"\0" * ((-len(slot)) % 4)
            enc = rdblib.crypt_bytes(slot, rdblib.RDI_KEY ^ rdblib.generate_key(fn))
            f.write(enc); f.write(b"\0" * ((-len(enc)) % 0x200))
            struct.pack_into("<IIB", dec, e, B + ls, (len(body) + 3) & ~3, flg)
            print(f"  wrote {fn:20s} raw={len(body):8d} comp={len(comp):7d} flg={flg:#x}")

    open(rdi_p + ".tmp", "wb").write(rdblib.crypt_bytes(bytes(dec), rdblib.RDI_KEY))
    os.replace(rdi_p + ".tmp", rdi_p)
    # 回讀驗證
    dec2 = rdblib.crypt_bytes(open(rdi_p, "rb").read(), rdblib.RDI_KEY)
    with open(rdb_p, "rb") as f:
        for fn in files:
            g, dsz, flg = struct.unpack_from("<IIB", dec2, eo + idx_of[fn] * 9)
            f.seek((g - B) * 0x200)
            k = rdblib.RDI_KEY ^ rdblib.generate_key(fn)
            csz = struct.unpack_from("<I", rdblib.crypt_bytes(f.read(32), k), 0x18)[0]
            f.seek((g - B) * 0x200)
            tot = 32 + csz; tot += (-tot) % 4
            s = rdblib.crypt_bytes(f.read(tot), k)[32:32 + csz]
            body = zlib.decompress(s) if flg == 0x20 else s
            assert body == open(os.path.join(OUT, fn), "rb").read(), fn
    print(f"install OK & verified: {len(files)} UI CHK files")


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "build"
    if mode == "build":
        build()
    elif mode == "install":
        install()
    elif mode == "all":
        build()
        install()
