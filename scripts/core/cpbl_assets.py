#!/usr/bin/env python3
"""
繪製中職六隊專屬隊徽旗幟（FLAG_SCSR.CHK）與 3D 球衣／球帽／隊徽貼圖（PU_D_030XX.CHK）：
  0: 樂天桃猿 (PU_D_03034) — 酒紅 + 白 + 金
  1: 富邦悍將 (PU_D_03001) — 悍將寶藍 + 白 + 銀
  2: 統一獅   (PU_D_03003) — 猛獅橘 + 黑 + 白
  3: 中信兄弟 (PU_D_03026) — 兄弟榮耀黃 + 深藍
  4: 味全龍   (PU_D_03004) — 龍魂大紅 + 白
  5: 台鋼雄鷹 (PU_D_03012) — 台鋼墨綠 + 金黃 + 白
"""
import os
import sys

import etcpak
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import imgtext as T
import txlib

# 6 CPBL Teams visual palette
CPBL_VISUALS = [
    {
        "idx": 0,
        "pu_chk": "PU_D_03034.CHK",
        "name": "樂天桃猿",
        "en": "MONKEYS",
        "cap_letter": "R",
        "chest_letter": "RM",
        "primary": (140, 18, 48),       # 酒紅
        "secondary": (22, 22, 26),      # 黑
        "accent": (235, 195, 75),       # 金
        "shirt": (245, 245, 248),       # 白主場球衣
        "pants": (245, 245, 248),
        "cap": (140, 18, 48),           # 酒紅帽
        "brim": (22, 22, 26),           # 黑帽簷
        "logo_fg": (255, 255, 255),
        "logo_st": (140, 18, 48),
    },
    {
        "idx": 1,
        "pu_chk": "PU_D_03001.CHK",
        "name": "富邦悍將",
        "en": "GUARDIANS",
        "cap_letter": "G",
        "chest_letter": "FG",
        "primary": (12, 54, 138),       # 悍將藍
        "secondary": (28, 108, 210),    # 亮藍
        "accent": (220, 232, 248),      # 銀白
        "shirt": (246, 248, 252),       # 白主場球衣
        "pants": (246, 248, 252),
        "cap": (12, 54, 138),           # 寶藍帽
        "brim": (12, 54, 138),
        "logo_fg": (255, 255, 255),
        "logo_st": (12, 54, 138),
    },
    {
        "idx": 2,
        "pu_chk": "PU_D_03003.CHK",
        "name": "統一獅",
        "en": "UNI-LIONS",
        "cap_letter": "L",
        "chest_letter": "UL",
        "primary": (235, 102, 12),      # 猛獅橘
        "secondary": (24, 24, 28),      # 黑
        "accent": (255, 255, 255),      # 白
        "shirt": (248, 248, 248),       # 白主場球衣
        "pants": (248, 248, 248),
        "cap": (24, 24, 28),            # 黑帽
        "brim": (235, 102, 12),         # 橘帽簷
        "logo_fg": (235, 102, 12),
        "logo_st": (24, 24, 28),
    },
    {
        "idx": 3,
        "pu_chk": "PU_D_03026.CHK",
        "name": "中信兄弟",
        "en": "BROTHERS",
        "cap_letter": "B",
        "chest_letter": "B",
        "primary": (246, 200, 14),      # 兄弟榮耀黃
        "secondary": (14, 34, 88),      # 深藏青藍
        "accent": (255, 255, 255),
        "shirt": (246, 200, 14),        # 經典兄弟黃球衣！
        "pants": (246, 246, 246),       # 白褲
        "cap": (14, 34, 88),            # 深藍帽
        "brim": (246, 200, 14),         # 黃帽簷
        "logo_fg": (246, 200, 14),
        "logo_st": (14, 34, 88),
    },
    {
        "idx": 4,
        "pu_chk": "PU_D_03004.CHK",
        "name": "味全龍",
        "en": "DRAGONS",
        "cap_letter": "W",
        "chest_letter": "W",
        "primary": (205, 20, 30),       # 龍魂大紅
        "secondary": (245, 245, 245),   # 白
        "accent": (245, 215, 90),       # 金
        "shirt": (205, 20, 30),         # 經典味全紅球衣！
        "pants": (248, 248, 248),
        "cap": (205, 20, 30),           # 紅帽
        "brim": (205, 20, 30),
        "logo_fg": (255, 255, 255),
        "logo_st": (130, 10, 18),
    },
    {
        "idx": 5,
        "pu_chk": "PU_D_03012.CHK",
        "name": "台鋼雄鷹",
        "en": "TSG HAWKS",
        "cap_letter": "T",
        "chest_letter": "TSG",
        "primary": (0, 104, 72),        # 台鋼墨綠
        "secondary": (238, 194, 36),    # 金黃
        "accent": (255, 255, 255),
        "shirt": (246, 248, 246),       # 白主場球衣
        "pants": (246, 248, 246),
        "cap": (0, 104, 72),            # 台鋼綠帽
        "brim": (0, 104, 72),
        "logo_fg": (238, 194, 36),
        "logo_st": (0, 72, 48),
    },
]


def _tegra_mip_bh(hb: int, base_bh: int) -> int:
    bh = base_bh
    while bh > 1 and (bh * 8) >= hb * 2:
        bh //= 2
    return bh


def encode_bc7_swizzle(arr: np.ndarray, t: dict, orig_body: bytes | None = None) -> bytes:
    """Encode RGBA image to BC7 + Tegra X1 block-linear swizzle, INCLUDING full mipmap chain
    if the NX SUR header declares mipmaps > 1 (fixes uniforms turning solid black at far camera distances!)."""
    h, w = arr.shape[:2]
    assert w == t["w"] and h == t["h"]

    # Read mipmap count & offsets from NX SUR header if orig_body is provided
    mips = 1
    offs = (0,)
    if orig_body is not None and "chunk" in t:
        import struct
        c = t["chunk"]
        m = struct.unpack_from("<I", orig_body, c + 0x90)[0]
        if 1 <= m <= 16:
            mips = m
            offs = struct.unpack_from(f"<{mips}I", orig_body, c + 0x98)

    base_bh = 1 << t["bh"]
    if mips <= 1:
        raw_rgba = np.ascontiguousarray(arr, dtype=np.uint8).tobytes()
        bc7 = etcpak.compress_bc7(raw_rgba, w, h)
        wb = ((w + 3) // 4) * 16
        hb = (h + 3) // 4
        lin = np.frombuffer(bc7, dtype=np.uint8).reshape(hb, wb)
        return txlib.swizzle(lin, wb, hb, base_bh, t["blob"])

    out = bytearray(t["blob"])
    src_im = Image.fromarray(np.ascontiguousarray(arr, dtype=np.uint8), mode="RGBA")
    mw, mh = w, h
    for m in range(mips):
        m_off = offs[m]
        m_end = offs[m + 1] if (m + 1 < mips) else t["blob"]
        m_sz = m_end - m_off
        if m == 0:
            mip_im = src_im
        else:
            mip_im = src_im.resize((mw, mh), Image.LANCZOS)
        # Pad tiny mips (< 4x4) to 4x4 for etcpak BC7 compression
        pw, ph = max(4, (mw + 3) & ~3), max(4, (mh + 3) & ~3)
        if pw != mw or ph != mh:
            mip_im = mip_im.resize((pw, ph), Image.NEAREST)
        mip_arr = np.ascontiguousarray(np.array(mip_im, dtype=np.uint8))
        bc7 = etcpak.compress_bc7(mip_arr.tobytes(), pw, ph)
        wb = (pw // 4) * 16
        hb = ph // 4
        lin = np.frombuffer(bc7, dtype=np.uint8).reshape(hb, wb)
        bh = _tegra_mip_bh(hb, base_bh)
        out[m_off:m_end] = txlib.swizzle(lin, wb, hb, bh, m_sz)
        mw = max(1, mw // 2)
        mh = max(1, mh // 2)
    return bytes(out)


def draw_team_flag(spec: dict, w: int, h: int) -> np.ndarray:
    """Draw a crisp CPBL team flag/emblem at (w, h) using 4x supersampling."""
    ss = 4
    W, H = w * ss, h * ss
    im = Image.new("RGBA", (W, H), spec["primary"] + (255,))
    d = ImageDraw.Draw(im)

    # Diagonal dynamic accent stripes on left/right
    d.polygon([(0, 0), (int(W * 0.22), 0), (int(W * 0.10), H), (0, H)], fill=spec["secondary"] + (255,))
    d.polygon([(int(W * 0.90), 0), (W, 0), (W, H), (int(W * 0.78), H)], fill=spec["secondary"] + (255,))
    # Inner sleek frame
    bw = max(4, int(H * 0.045))
    d.rectangle((bw, bw, W - bw - 1, H - bw - 1), outline=spec["accent"] + (255,), width=bw)

    # Left circular crest with team letter
    r = int(H * 0.34)
    cx, cy = int(W * 0.24), H // 2
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=spec["secondary"] + (255,), outline=spec["accent"] + (255,), width=max(4, bw))
    f_let = T.font(int(r * 1.45), "semibold")
    bb = d.textbbox((0, 0), spec["cap_letter"], font=f_let, stroke_width=4)
    d.text((cx - (bb[2] - bb[0]) // 2 - bb[0], cy - (bb[3] - bb[1]) // 2 - bb[1]),
           spec["cap_letter"], font=f_let, fill=spec["accent"] + (255,), stroke_width=4, stroke_fill=spec["primary"] + (255,))

    # Right side: Traditional Chinese team name + English subtitle
    rx = int(W * 0.44)
    f_zh = T.font(int(H * 0.36), "semibold")
    tc = spec["name"]
    bbz = d.textbbox((0, 0), tc, font=f_zh, stroke_width=8)
    tw = bbz[2] - bbz[0]
    avail_w = int(W * 0.50)
    if tw > avail_w:
        f_zh = T.font(int(H * 0.36 * avail_w / tw), "semibold")
        bbz = d.textbbox((0, 0), tc, font=f_zh, stroke_width=8)
    tx = rx + (avail_w - (bbz[2] - bbz[0])) // 2 - bbz[0]
    ty = int(H * 0.22) - bbz[1]
    fg_col = (255, 255, 255) if spec["idx"] != 3 else (14, 34, 88)
    st_col = (15, 15, 20) if spec["idx"] != 3 else (255, 255, 255)
    d.text((tx, ty), tc, font=f_zh, fill=fg_col + (255,), stroke_width=8, stroke_fill=st_col + (255,))

    f_en = T.font(int(H * 0.16), "semibold")
    bbe = d.textbbox((0, 0), spec["en"], font=f_en, stroke_width=4)
    ex = rx + (avail_w - (bbe[2] - bbe[0])) // 2 - bbe[0]
    ey = int(H * 0.66) - bbe[1]
    d.text((ex, ey), spec["en"], font=f_en, fill=spec["accent"] + (255,), stroke_width=4, stroke_fill=st_col + (255,))

    return np.array(im.resize((w, h), Image.LANCZOS))


def paint_uniform_uni(spec: dict, w: int, h: int) -> np.ndarray:
    """Paint 512x256 3D uniform texture (shirt + accent trim + pants + undershirt/socks)."""
    im = Image.new("RGBA", (w, h), spec["shirt"] + (255,))
    d = ImageDraw.Draw(im)
    # Subtle pinstripes for Rakuten / Fubon / Brothers
    if spec["idx"] in (0, 1):
        sc = tuple(int(0.82 * a + 0.18 * b) for a, b in zip(spec["shirt"], spec["primary"]))
        for x in range(0, w, 12):
            d.line([(x, 0), (x, int(h * 0.44))], fill=sc + (255,), width=1)
    # Sleeve / collar / belt trim band (y: 44%..56%)
    d.rectangle((0, int(h * 0.44), w, int(h * 0.56)), fill=spec["primary"] + (255,))
    d.rectangle((0, int(h * 0.44), w, int(h * 0.46)), fill=spec["accent"] + (255,))
    # Pants region (y: 56%..75%)
    d.rectangle((0, int(h * 0.56), w, int(h * 0.75)), fill=spec["pants"] + (255,))
    # Undershirt sleeves + socks region (y: 75%..100%)
    d.rectangle((0, int(h * 0.75), w, h), fill=spec["primary"] + (255,))
    # Belt/center accent box at bottom
    d.rectangle((int(w * 0.50), int(h * 0.75), int(w * 0.63), h), fill=spec["secondary"] + (255,))
    return np.array(im)


def paint_uniform_cap(spec: dict, orig_arr: np.ndarray) -> np.ndarray:
    """Recolor 256x256 cap/helmet texture while preserving vent holes & green under-brim."""
    h, w = orig_arr.shape[:2]
    im = Image.new("RGBA", (w, h), spec["cap"] + (255,))
    d = ImageDraw.Draw(im)
    # Brim region (y: 47%..70%)
    d.rectangle((0, int(h * 0.47), w, int(h * 0.70)), fill=spec["brim"] + (255,))
    # Keep green under-brim (right half of middle band)
    d.ellipse((int(w * 0.55), int(h * 0.52), int(w * 0.94), int(h * 0.72)), fill=(22, 108, 38, 255))
    # Preserve dark shading/vent dots from original cap
    out = np.array(im)
    dark = (T.lum(orig_arr[..., :3]) < 55) & (orig_arr[..., 3] > 200)
    out[dark] = orig_arr[dark]
    return out


def paint_uniform_logo(spec: dict, w: int, h: int) -> np.ndarray:
    """Paint 128x128 chest + cap logo (transparent background)."""
    ss = 4
    W, H = w * ss, h * ss
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # Upper-left: chest emblem
    f1 = T.font(int(H * 0.40), "semibold")
    s1 = spec["chest_letter"]
    bb1 = d.textbbox((0, 0), s1, font=f1, stroke_width=10)
    if bb1[2] - bb1[0] > int(W * 0.72):
        f1 = T.font(int(H * 0.40 * (W * 0.72) / (bb1[2] - bb1[0])), "semibold")
        bb1 = d.textbbox((0, 0), s1, font=f1, stroke_width=10)
    d.text((int(W * 0.08) - bb1[0], int(H * 0.06) - bb1[1]), s1, font=f1,
           fill=spec["logo_fg"] + (255,), stroke_width=10, stroke_fill=spec["logo_st"] + (255,))
    # Lower-mid: cap emblem
    f2 = T.font(int(H * 0.34), "semibold")
    s2 = spec["cap_letter"]
    bb2 = d.textbbox((0, 0), s2, font=f2, stroke_width=8)
    d.text((int(W * 0.36) - bb2[0], int(H * 0.54) - bb2[1]), s2, font=f2,
           fill=spec["logo_fg"] + (255,), stroke_width=8, stroke_fill=spec["logo_st"] + (255,))
    return np.array(im.resize((w, h), Image.LANCZOS))


def build_cpbl_flags_and_uniforms(rdi) -> dict[str, bytes]:
    """Return dict of patched CHK bodies: FLAG_SCSR.CHK + all 6 PU_D_030XX.CHK."""
    out_chks = {}

    # 1. Patch FLAG_SCSR.CHK (indices 0..5 = large 256x128, 17..22 = small 128x64)
    _, flag_body = rdi.read_chk("FLAG_SCSR.CHK")
    fbuf = bytearray(flag_body)
    floc = txlib.locate(flag_body)
    for spec in CPBL_VISUALS:
        for tex_idx in (spec["idx"], spec["idx"] + 17):
            t, off = floc[tex_idx]
            arr = draw_team_flag(spec, t["w"], t["h"])
            blob = encode_bc7_swizzle(arr, t, orig_body=flag_body)
            assert len(blob) == t["blob"]
            fbuf[off : off + t["blob"]] = blob
    out_chks["FLAG_SCSR.CHK"] = bytes(fbuf)
    print("Patched FLAG_SCSR.CHK: 6 CPBL team flags (large + small, 12 BC7 textures)", flush=True)

    # 2. Patch the 5 clean flg=0x20 3D Uniform CHKs using pro_uniforms.py (Konami exact UV + 3D shading + official cap logo & chest wordmark!)
    import pro_uniforms
    NAME_MAP = {"統一獅": "統一7-ELEVEn獅"}
    for spec in CPBL_VISUALS:
        fn = spec["pu_chk"]
        _, _, flg = rdi.entries[rdi.name_to_idx[fn]]
        if flg != 0x20:
            print(f"Skipping {fn:16s} ({spec['name']}): flg=0x{flg:02x} (keeping original safe uniform)", flush=True)
            continue
        _, ubody = rdi.read_chk(fn)
        pro_name = NAME_MAP.get(spec["name"], spec["name"])
        patched_body, changed = pro_uniforms.patch_single_uniform_chk(ubody, pro_name)
        out_chks[fn] = patched_body
        print(f"Patched {fn:16s} ({spec['name']}): {changed} PRO 3D uniform/cap/logo/catcher BC7 textures", flush=True)

    return out_chks
