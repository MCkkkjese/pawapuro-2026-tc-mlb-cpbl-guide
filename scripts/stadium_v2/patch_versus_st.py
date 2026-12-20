#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
patch_versus_st.py — 替換對戰「選擇球場」頁面真正讀取的 VERSUS_ST.CHK：
  1) VS_stselect_00.tsr (2048x1024 BC7 按鈕圖集) 中的 15 顆 MLB 球場按鈕（實景縮圖＋藍底白字中文名）
  2) VS_stselect_st_XX.tsr (1024x512 BC7 日間大預覽圖)
  3) VS_stselect_st_XX_n.tsr (1024x512 BC7 夜間大預覽圖)
"""
import os, sys, struct, zlib, time, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance

sys.path.insert(0, "/Volumes/威中Mac/Switch模擬器相關/拆包遊戲/pawapuro2026/work")
sys.path.insert(0, "/Volumes/威中Mac/Switch模擬器相關/重做實況野球/libs")
import build_cpbl_mod, cpbl_assets, txlib, rdblib

HERE = os.path.dirname(os.path.abspath(__file__))
OVERVIEW = os.path.join(HERE, "verify", "精選16座總覽")
FINAL_DIR = os.path.join(HERE, "verify", "1220_final")
TOUR_DIR = os.path.join(HERE, "verify", "1220_tour")
OUT = os.path.join(HERE, "verify", "ui_patch_out")
MOD_CDVD = "/Volumes/威中Mac/本地switch/games/2026-2027/mods/S2Arm_Stadium_Mod/romfs/cdvdroot"
FONT_PATH = "/System/Library/Fonts/STHeiti Medium.ttc"

ROWS = [(4, 124), (132, 252), (260, 380), (388, 508)]
COLS = [(8, 184), (204, 380), (400, 576), (596, 772), (792, 968), (988, 1164), (1184, 1360), (1380, 1556), (1576, 1752)]

# (st編號, 按鈕網格 row, col, 按鈕簡稱, 優先圖片清單)
MLB_BTNS = [
    ("06", 2, 0, "芬威球場", [os.path.join(FINAL_DIR, "fenway_fix_14_bat.png"), os.path.join(OVERVIEW, "01_波士頓芬威.jpg")]),
    ("27", 2, 2, "洋基球場", [os.path.join(OVERVIEW, "02_紐約洋基.jpg")]),
    ("28", 2, 3, "道奇球場", [os.path.join(TOUR_DIR, "s01_dodger.png"), os.path.join(OVERVIEW, "03_洛杉磯道奇.jpg")]),
    ("38", 3, 6, "瑞格利場", [os.path.join(OVERVIEW, "04_芝加哥瑞格利_名字錯.jpg")]),
    ("18", 1, 7, "甲骨文",   [os.path.join(FINAL_DIR, "live_02_oracle.png"), os.path.join(OVERVIEW, "05_舊金山甲骨文_計分板白.jpg")]),
    ("30", 3, 1, "勇士球場", [os.path.join(OVERVIEW, "06_亞特蘭大Truist.jpg")]),
    ("31", 3, 2, "費城人",   [os.path.join(OVERVIEW, "07_費城市民銀行.jpg")]),
    ("17", 0, 8, "花旗球場", [os.path.join(FINAL_DIR, "live_03_citi_bat.png"), os.path.join(OVERVIEW, "08_紐約花旗.jpg")]),
    ("16", 0, 7, "教士沛可", [os.path.join(OVERVIEW, "09_聖地牙哥沛可.jpg")]),
    ("24", 2, 7, "水手球場", [os.path.join(OVERVIEW, "10_西雅圖TMobile.jpg")]),
    ("25", 2, 8, "美粒果",   [os.path.join(OVERVIEW, "11_休士頓美粒果_閃退已修.jpg")]),
    ("15", 1, 8, "天使球場", [os.path.join(OVERVIEW, "12_安那罕天使.jpg")]),
    ("13", 0, 6, "金鶯球場", [os.path.join(OVERVIEW, "13_巴爾的摩金鶯.jpg")]),
    ("29", 2, 1, "庫爾斯",   [os.path.join(OVERVIEW, "14_丹佛庫爾斯.jpg")]),
    ("33", 3, 4, "大通球場", [os.path.join(OVERVIEW, "15_亞利桑那大通_夜.jpg")]),
]


def load_crop(paths, tw, th, night=False):
    p = next((x for x in paths if os.path.exists(x)), None)
    assert p, f"找不到圖片: {paths}"
    im = Image.open(p).convert("RGB")
    w, h = im.size
    if w >= 2000 and h >= 1400 and ("fenway_fix" in p or "s01_dodger" in p or "live_02" in p or "live_03" in p):
        im = im.crop((int(w * 0.068), int(h * 0.098), int(w * 0.932), int(h * 0.840)))
        cw, ch = im.size
        im = im.crop((0, 0, cw, int(ch * 0.86)))
    sw, sh = im.size
    tar, sar = tw / th, sw / sh
    if sar > tar:
        nw = int(sh * tar)
        x0 = (sw - nw) // 2
        im = im.crop((x0, 0, x0 + nw, sh))
    else:
        nh = int(sw / tar)
        y0 = max(0, int((sh - nh) * 0.22))
        im = im.crop((0, y0, sw, y0 + nh))
    im = im.resize((tw, th), Image.Resampling.LANCZOS)
    if night:
        im = ImageEnhance.Brightness(im).enhance(0.55)
        arr = np.asarray(im, np.float32)
        arr[:, :, 0] *= 0.84
        arr[:, :, 1] *= 0.92
        arr[:, :, 2] = np.clip(arr[:, :, 2] * 1.18, 0, 255)
        im = Image.fromarray(arr.astype(np.uint8), "RGB")
    return im.convert("RGBA")


def make_button_tile(paths, label, orig_tile_rgba):
    """保留原版按鈕圓角矩形 alpha 遮罩，重繪實景縮圖＋深藍漸層標籤列＋白字中文名稱。"""
    w, h = orig_tile_rgba.size  # 176 x 120
    bar_h = 36
    pic_h = h - bar_h
    tile = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    pic = load_crop(paths, w, pic_h + 2, night=False)
    tile.paste(pic, (0, 0))
    # 底部藍色漸層標籤條（貼近原版視覺風格）
    bar = Image.new("RGBA", (w, bar_h), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bar)
    for y in range(bar_h):
        t = y / max(1, bar_h - 1)
        r = int(28 * (1 - t) + 12 * t)
        g = int(112 * (1 - t) + 64 * t)
        b = int(186 * (1 - t) + 128 * t)
        bd.line([(0, y), (w, y)], fill=(r, g, b, 255))
    bd.line([(0, 0), (w, 0)], fill=(120, 200, 255, 255), width=1)
    tile.paste(bar, (0, pic_h))
    # 清晰白字中文名稱＋深藍描邊
    draw = ImageDraw.Draw(tile)
    fsize = 28
    font = ImageFont.truetype(FONT_PATH, fsize)
    while True:
        bb = draw.textbbox((0, 0), label, font=font, stroke_width=2)
        if bb[2] - bb[0] <= w - 12 or fsize <= 18:
            break
        fsize -= 1
        font = ImageFont.truetype(FONT_PATH, fsize)
    bb = draw.textbbox((0, 0), label, font=font, stroke_width=2)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    x = (w - tw) // 2 - bb[0]
    y = pic_h + (bar_h - th) // 2 - bb[1] - 1
    draw.text((x + 1, y + 2), label, font=font, fill=(0, 18, 42, 210), stroke_width=2, stroke_fill=(0, 18, 42, 210))
    draw.text((x, y), label, font=font, fill=(255, 255, 255, 255), stroke_width=2, stroke_fill=(8, 32, 72, 255))
    # 套用原版按鈕的圓角 alpha 遮罩
    orig_a = np.asarray(orig_tile_rgba)[:, :, 3]
    arr = np.asarray(tile).copy()
    arr[:, :, 3] = orig_a
    return Image.fromarray(arr, "RGBA")


def run():
    os.makedirs(OUT, exist_ok=True)
    rdi = build_cpbl_mod.RepackRdiIndex()
    _, raw = rdi.read_chk("VERSUS_ST.CHK")
    buf = bytearray(raw)
    loc = txlib.locate(raw)
    by_code = {c: (lbl, paths) for c, _, _, lbl, paths in MLB_BTNS}

    # 1) Patch VS_stselect_00.tsr (atlas)
    t0, off0 = loc[0]
    assert "VS_stselect_00" in t0["name"], t0["name"]
    atlas = Image.fromarray(txlib.decode_bc7(raw, t0, off0), "RGBA")
    for code, r, c, label, paths in MLB_BTNS:
        y0, y1 = ROWS[r]
        x0, x1 = COLS[c]
        orig_tile = atlas.crop((x0, y0, x1, y1))
        new_tile = make_button_tile(paths, label, orig_tile)
        atlas.paste(new_tile, (x0, y0))
        print(f"  [BTN] st_{code} r={r} c={c} -> {label}")
    # 儲存預覽圖供檢查
    atlas.save(os.path.join(OUT, "VS_stselect_00_patched.png"))
    enc0 = cpbl_assets.encode_bc7_swizzle(np.asarray(atlas, np.uint8), t0, orig_body=raw)
    assert len(enc0) == t0["blob"]
    buf[off0:off0 + t0["blob"]] = enc0

    # 2) Patch VS_stselect_st_XX.tsr & VS_stselect_st_XX_n.tsr
    n_day = n_night = 0
    for t, off in loc[1:]:
        nm = t["name"]
        for code, (label, paths) in by_code.items():
            if nm.endswith(f"st_{code}.tsr"):
                im = load_crop(paths, t["w"], t["h"], night=False)
                enc = cpbl_assets.encode_bc7_swizzle(np.asarray(im, np.uint8), t, orig_body=raw)
                assert len(enc) == t["blob"]
                buf[off:off + t["blob"]] = enc
                n_day += 1
                break
            elif nm.endswith(f"st_{code}_n.tsr"):
                im = load_crop(paths, t["w"], t["h"], night=True)
                enc = cpbl_assets.encode_bc7_swizzle(np.asarray(im, np.uint8), t, orig_body=raw)
                assert len(enc) == t["blob"]
                buf[off:off + t["blob"]] = enc
                n_night += 1
                break

    out_chk = os.path.join(OUT, "VERSUS_ST.CHK")
    open(out_chk, "wb").write(buf)
    print(f"VERSUS_ST.CHK build OK: buttons=15, day_prev={n_day}, night_prev={n_night}, size={len(buf)/1e6:.1f}MB")

    # Install into S2Arm_Stadium_Mod
    rdi_p = os.path.join(MOD_CDVD, "RES00.RDI")
    rdb_p = os.path.join(MOD_CDVD, "RES10.RDB")
    bk = os.path.join(HERE, "backup_mod_" + time.strftime("%Y%m%d_%H%M%S") + "_pre_versus_st")
    os.makedirs(bk, exist_ok=True)
    shutil.copy2(rdi_p, bk)
    dec = bytearray(rdblib.crypt_bytes(open(rdi_p, "rb").read(), rdblib.RDI_KEY))
    flag3, fcnt = struct.unpack_from("<II", dec, 12)
    t2 = struct.unpack_from("<I", dec, 36)[0]
    noo = 48 + (16 if flag3 == 2 else 8)
    no = struct.unpack_from(f"<{fcnt}I", dec, noo)
    eo = noo + fcnt * 4
    nb = eo + fcnt * 9 + t2 * 8
    idx_of = {dec[nb + o:dec.index(b"\0", nb + o)].decode(): i for i, o in enumerate(no)}
    B = rdblib.RES10_SECTOR_BASE

    fn = "VERSUS_ST.CHK"
    body = bytes(buf)
    i = idx_of[fn]; e = eo + i * 9
    _, _, flg = struct.unpack_from("<IIB", dec, e)
    with open(rdb_p, "r+b") as f:
        f.seek(0, os.SEEK_END)
        cur = f.tell(); pad = (-cur) % 0x200
        f.write(b"\0" * pad); cur += pad
        ls = cur // 0x200
        h = bytearray(32); nm_b = fn.encode()[:23]; h[:len(nm_b)] = nm_b
        comp = zlib.compress(body, 6) if flg == 0x20 else body
        struct.pack_into("<II", h, 0x18, len(comp), ls)
        slot = bytes(h) + comp
        slot += b"\0" * ((-len(slot)) % 4)
        enc = rdblib.crypt_bytes(slot, rdblib.RDI_KEY ^ rdblib.generate_key(fn))
        f.write(enc); f.write(b"\0" * ((-len(enc)) % 0x200))
        struct.pack_into("<IIB", dec, e, B + ls, (len(body) + 3) & ~3, flg)
    open(rdi_p + ".tmp", "wb").write(rdblib.crypt_bytes(bytes(dec), rdblib.RDI_KEY))
    os.replace(rdi_p + ".tmp", rdi_p)

    # 回讀驗證
    dec2 = rdblib.crypt_bytes(open(rdi_p, "rb").read(), rdblib.RDI_KEY)
    g, dsz, flg = struct.unpack_from("<IIB", dec2, eo + idx_of[fn] * 9)
    with open(rdb_p, "rb") as f:
        f.seek((g - B) * 0x200)
        k = rdblib.RDI_KEY ^ rdblib.generate_key(fn)
        csz = struct.unpack_from("<I", rdblib.crypt_bytes(f.read(32), k), 0x18)[0]
        f.seek((g - B) * 0x200)
        tot = 32 + csz; tot += (-tot) % 4
        s = rdblib.crypt_bytes(f.read(tot), k)[32:32 + csz]
        got = zlib.decompress(s) if flg == 0x20 else s
        assert got == body, "verify mismatch!"
    print(f"install OK & verified: {fn} (raw={len(body)}, comp={len(comp)}, flg={flg:#x})")


if __name__ == "__main__":
    run()
