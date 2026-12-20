#!/usr/bin/env python3
"""
pro_uniforms.py — 依據 Konami 原版 PU_D_00000.CHK / PU_D_01516.CHK 精準 UV 展開圖打造的
36 隊（中職 6 隊 + MLB 30 隊）高品質 3D 球衣、球帽、頭盔與官方隊徽引擎：
  - 512x256 球衣 UV：100% 沿用 Konami 原版腰帶／皮帶環／腰帶扣／內衣袖／球襪／鞋邊精準遮罩，
    並依各隊真實主場球衣加入領口滾邊、門襟細邊、真實條紋（洋基／小熊／大都會／費城人／教士／白襪／洛磯／雙城）
    與真實主場底色（巨人／教士／釀酒人奶油白、道奇／洋基純白等）。
  - 256x256 球帽／頭盔 UV：保留原版頭盔陰影、耳罩孔、內墊與灰色帽簷底，精準上色帽身／頭盔與帽簷。
  - 128x128 Logo UV（精準對齊原版上下分區）：
      * 上半部 (y=4..60)  ：官方透明隊徽 PNG（球帽＋打擊頭盔正面）
      * 下半部 (y=68..122)：經典職棒胸前橫幅隊名（含雙色描邊與立體陰影，對齊 Konami 原版 BlueWave 比例）
  - 256x256 捕手護具 UV：依原圖明暗光影轉染為各隊主色系。
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

WORK_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, WORK_DIR)

import cpbl_assets
import txlib

LOGO_DIR = os.path.join(WORK_DIR, "team_logos")
REF_DIR = os.path.join(WORK_DIR, "uni_ref")

# 36 隊真實主場球衣設計規格：
# wordmark, logo_file, primary, secondary, accent, shirt, pants, cap, brim, style
# style: "pinstripe" | "piping" | "collar" | "classic"
PRO_UNI_SPECS = {
    # --- 中職 6 隊 (CPBL) ---
    "樂天桃猿":       ("MONKEYS",   "cpbl_rakuten.png",   (138, 18, 48),  (28, 28, 32),   (228, 188, 72),  (246, 246, 248), (246, 246, 248), (138, 18, 48),  (22, 22, 26),   "piping"),
    "富邦悍將":       ("GUARDIANS", "cpbl_fubon.png",     (12, 54, 138),  (28, 118, 210), (218, 230, 246), (246, 248, 252), (246, 248, 252), (12, 54, 138),  (12, 54, 138),  "piping"),
    "統一7-ELEVEn獅": ("LIONS",     "cpbl_unilions.png",  (236, 102, 16), (20, 20, 24),   (24, 132, 68),   (248, 248, 248), (248, 248, 248), (20, 20, 24),   (236, 102, 16), "piping"),
    "中信兄弟":       ("BROTHERS",  "cpbl_brothers.png",  (14, 34, 88),   (246, 204, 24), (246, 204, 24),  (248, 212, 34),  (248, 248, 248), (14, 34, 88),   (246, 204, 24), "collar"),
    "味全龍":         ("DRAGONS",   "cpbl_dragons.png",   (204, 18, 36),  (24, 24, 28),   (255, 255, 255), (248, 248, 248), (248, 248, 248), (204, 18, 36),  (204, 18, 36),  "piping"),
    "台鋼雄鷹":       ("HAWKS",     "cpbl_tsg.png",       (12, 76, 54),   (218, 174, 58), (218, 174, 58),  (246, 248, 246), (246, 248, 246), (12, 76, 54),   (12, 76, 54),   "piping"),
    # --- MLB 30 隊 ---
    "洛杉磯道奇":     ("Dodgers",   "mlb_lad.png", (0, 90, 156),   (239, 62, 66),  (0, 90, 156),    (248, 249, 252), (248, 249, 252), (0, 90, 156),   (0, 90, 156),   "classic"),
    "紐約洋基":       ("Yankees",   "mlb_nyy.png", (12, 35, 64),   (196, 206, 211),(12, 35, 64),    (248, 249, 252), (248, 249, 252), (12, 35, 64),   (12, 35, 64),   "pinstripe"),
    "波士頓紅襪":     ("RED SOX",   "mlb_bos.png", (189, 48, 57),  (12, 35, 64),   (189, 48, 57),   (248, 247, 244), (248, 247, 244), (12, 35, 64),   (12, 35, 64),   "piping"),
    "休士頓太空人":   ("ASTROS",    "mlb_hou.png", (0, 45, 98),    (235, 110, 31), (235, 110, 31),  (248, 249, 252), (248, 249, 252), (0, 45, 98),    (235, 110, 31), "piping"),
    "聖地牙哥教士":   ("PADRES",    "mlb_sd.png",  (47, 36, 29),   (255, 196, 37), (255, 196, 37),  (245, 240, 230), (245, 240, 230), (47, 36, 29),   (47, 36, 29),   "pinstripe"),
    "紐約大都會":     ("Mets",      "mlb_nym.png", (0, 45, 114),   (255, 89, 16),  (255, 89, 16),   (248, 249, 252), (248, 249, 252), (0, 45, 114),   (0, 45, 114),   "pinstripe"),
    "費城費城人":     ("Phillies",  "mlb_phi.png", (232, 24, 40),  (0, 45, 114),   (232, 24, 40),   (246, 242, 236), (246, 242, 236), (232, 24, 40),  (232, 24, 40),  "pinstripe"),
    "亞特蘭大勇士":   ("Braves",    "mlb_atl.png", (19, 39, 79),   (206, 17, 65),  (206, 17, 65),   (248, 249, 252), (248, 249, 252), (19, 39, 79),   (206, 17, 65),  "piping"),
    "巴爾的摩金鶯":   ("Orioles",   "mlb_bal.png", (223, 70, 1),   (20, 20, 22),   (223, 70, 1),    (248, 248, 248), (248, 248, 248), (20, 20, 22),   (223, 70, 1),   "piping"),
    "芝加哥小熊":     ("CUBS",      "mlb_chc.png", (14, 51, 134),  (204, 52, 51),  (204, 52, 51),   (248, 249, 252), (248, 249, 252), (14, 51, 134),  (14, 51, 134),  "pinstripe"),
    "德州遊騎兵":     ("RANGERS",   "mlb_tex.png", (0, 50, 120),   (192, 17, 31),  (192, 17, 31),   (248, 249, 252), (248, 249, 252), (0, 50, 120),   (0, 50, 120),   "piping"),
    "西雅圖水手":     ("Mariners",  "mlb_sea.png", (12, 44, 86),   (0, 92, 92),    (0, 92, 92),     (248, 249, 252), (248, 249, 252), (12, 44, 86),   (0, 92, 92),    "piping"),
    "多倫多藍鳥":     ("BLUE JAYS", "mlb_tor.png", (19, 74, 142),  (29, 45, 92),   (232, 41, 28),   (248, 250, 252), (248, 250, 252), (19, 74, 142),  (19, 74, 142),  "piping"),
    "克里夫蘭守護者": ("Guardians", "mlb_cle.png", (12, 35, 64),   (227, 25, 55),  (227, 25, 55),   (248, 249, 252), (248, 249, 252), (12, 35, 64),   (227, 25, 55),  "piping"),
    "密爾瓦基釀酒人": ("Brewers",   "mlb_mil.png", (18, 40, 75),   (255, 197, 47), (255, 197, 47),  (245, 241, 232), (245, 241, 232), (18, 40, 75),   (18, 40, 75),   "collar"),
    "亞利桑那響尾蛇": ("D-BACKS",   "mlb_ari.png", (167, 25, 48),  (48, 206, 216), (20, 20, 22),    (248, 248, 248), (248, 248, 248), (167, 25, 48),  (20, 20, 22),   "collar"),
    "明尼蘇達雙城":   ("Twins",     "mlb_min.png", (0, 43, 92),    (211, 17, 69),  (211, 17, 69),   (248, 249, 252), (248, 249, 252), (0, 43, 92),    (0, 43, 92),    "pinstripe"),
    "堪薩斯市皇家":   ("Royals",    "mlb_kc.png",  (0, 70, 135),   (189, 155, 96), (189, 155, 96),  (248, 250, 252), (248, 250, 252), (0, 70, 135),   (0, 70, 135),   "piping"),
    "底特律老虎":     ("Tigers",    "mlb_det.png", (12, 35, 64),   (250, 70, 22),  (12, 35, 64),    (248, 249, 252), (248, 249, 252), (12, 35, 64),   (12, 35, 64),   "classic"),
    "舊金山巨人":     ("GIANTS",    "mlb_sf.png",  (253, 90, 30),  (28, 26, 24),   (253, 90, 30),   (244, 236, 222), (244, 236, 222), (28, 26, 24),   (28, 26, 24),   "piping"),
    "坦帕灣光芒":     ("RAYS",      "mlb_tb.png",  (9, 44, 92),    (143, 188, 230),(245, 209, 48),  (248, 250, 252), (248, 250, 252), (9, 44, 92),    (9, 44, 92),    "piping"),
    "辛辛那提紅人":   ("REDS",      "mlb_cin.png", (198, 1, 31),   (20, 20, 22),   (198, 1, 31),    (248, 248, 248), (248, 248, 248), (198, 1, 31),   (198, 1, 31),   "piping"),
    "聖路易紅雀":     ("Cardinals", "mlb_stl.png", (196, 30, 58),  (12, 35, 64),   (196, 30, 58),   (248, 247, 244), (248, 247, 244), (196, 30, 58),  (196, 30, 58),  "piping"),
    "匹茲堡海盜":     ("Pirates",   "mlb_pit.png", (39, 37, 31),   (253, 184, 39), (253, 184, 39),  (248, 248, 246), (248, 248, 246), (39, 37, 31),   (39, 37, 31),   "piping"),
    "洛杉磯天使":     ("Angels",    "mlb_laa.png", (186, 0, 33),   (0, 50, 99),    (186, 0, 33),    (248, 248, 248), (248, 248, 248), (186, 0, 33),   (186, 0, 33),   "piping"),
    "邁阿密馬林魚":   ("MIAMI",     "mlb_mia.png", (0, 163, 224),  (239, 51, 64),  (20, 20, 22),    (248, 250, 252), (248, 250, 252), (20, 20, 22),   (0, 163, 224),  "piping"),
    "華盛頓國民":     ("Nationals", "mlb_wsh.png", (171, 0, 3),    (20, 34, 90),   (171, 0, 3),     (248, 249, 252), (248, 249, 252), (171, 0, 3),    (20, 34, 90),   "piping"),
    "奧克蘭運動家":   ("Athletics", "mlb_oak.png", (0, 56, 49),    (239, 178, 30), (239, 178, 30),  (248, 249, 248), (248, 249, 248), (0, 56, 49),    (239, 178, 30), "piping"),
    "科羅拉多洛磯":   ("ROCKIES",   "mlb_col.png", (51, 0, 111),   (20, 20, 22),   (51, 0, 111),    (248, 248, 250), (248, 248, 250), (20, 20, 22),   (51, 0, 111),   "pinstripe"),
    "芝加哥白襪":     ("Sox",       "mlb_chw.png", (32, 32, 34),   (196, 206, 211),(32, 32, 34),    (248, 248, 248), (248, 248, 248), (32, 32, 34),   (32, 32, 34),   "pinstripe"),
}

_TEMPLATE_UNI = None
_TEMPLATE_CAP = None


def _load_templates():
    global _TEMPLATE_UNI, _TEMPLATE_CAP
    if _TEMPLATE_UNI is None:
        # 載入已解出的 Konami 原版精準 UV 範本（PU_D_00000_00 & PU_D_01516_04）
        _TEMPLATE_UNI = np.array(Image.open(os.path.join(REF_DIR, "PU_D_00000_00_512x256.png")).convert("RGBA"))
        _TEMPLATE_CAP = np.array(Image.open(os.path.join(REF_DIR, "PU_D_01516_04_256x256.png")).convert("RGBA"))
    return _TEMPLATE_UNI, _TEMPLATE_CAP


def paint_pro_uni(spec: tuple, w: int, h: int) -> np.ndarray:
    """依據 Konami 原版 PU_D_00000_00 精準腰帶／皮帶環／內衣／球襪遮罩繪製真實職棒球衣"""
    _, _, primary, secondary, accent, shirt, pants, _, _, style = spec
    tmpl, _ = _load_templates()
    t_arr = np.array(Image.fromarray(tmpl).resize((w, h), Image.NEAREST))
    tr, tg, tb = t_arr[:, :, 0].astype(int), t_arr[:, :, 1].astype(int), t_arr[:, :, 2].astype(int)

    # 從原版 PU_D_00000_00 精準分離區域遮罩：
    # 紅色區 (R>180, G<60) = 腰帶(y<170)、內衣袖(y>=192, x<256)、球襪(y>=192, x>=320)
    # 深藍區 (B>90, R<40)  = 領口/腰帶扣
    # 灰暗區 (70<R<130, 70<G<130, 70<B<130) = 球鞋底邊
    is_red = (tr > 170) & (tg < 70) & (tb < 70)
    is_blue = (tb > 80) & (tr < 50) & (tg < 70)
    is_grey = (tr > 65) & (tr < 140) & (np.abs(tr - tg) < 15) & (np.abs(tr - tb) < 15)

    # 底層先畫上衣 (y < 0.50*h) 與球褲 (y >= 0.50*h)
    im = Image.new("RGBA", (w, h), shirt + (255,))
    dr = ImageDraw.Draw(im)
    y_split = int(h * 0.52)
    dr.rectangle([0, y_split, w, h], fill=pants + (255,))

    # 樣式細節（僅在上衣與球褲布面繪製，不蓋腰帶）
    if style == "pinstripe":
        sc = tuple(int(0.68 * a + 0.32 * b) for a, b in zip(shirt, primary))
        step = max(8, w // 48)
        pw = max(1, w // 380)
        for x in range(4, w, step):
            dr.line([(x, 0), (x, y_split)], fill=sc + (255,), width=pw)
            dr.line([(x, int(h * 0.56)), (x, int(h * 0.75))], fill=sc + (255,), width=pw)
    elif style == "collar":
        # 領口＋肩線撞色設計（對齊原版 PU_D_01516 領口 V 字線）
        c_pts = [(0, int(h * 0.09)), (int(w * 0.25), int(h * 0.18)), (int(w * 0.50), int(h * 0.09)), (w, int(h * 0.09)), (w, 0), (0, 0)]
        dr.polygon(c_pts, fill=primary + (255,))
        dr.line(c_pts[:4], fill=accent + (255,), width=max(2, h // 90))
    elif style == "piping":
        # 經典職棒 V 領細滾邊＋袖口滾邊＋球褲側邊滾邊
        c_line = [(0, int(h * 0.07)), (int(w * 0.25), int(h * 0.16)), (int(w * 0.50), int(h * 0.07)), (w, int(h * 0.07))]
        dr.line(c_line, fill=primary + (255,), width=max(2, h // 85))
        if accent != primary:
            c_line2 = [(x, y + max(2, h // 95)) for x, y in c_line]
            dr.line(c_line2, fill=accent + (255,), width=max(1, h // 140))

    # 細緻衣褶陰影（讓球衣看起來有真實布料立體感而非平塗色塊）
    arr = np.array(im, dtype=np.float32)
    yy = np.linspace(0, 1, h)[:, None]
    xx = np.linspace(0, 1, w)[None, :]
    # 柔和的織紋與微暗縫線陰影
    fold = 1.0 - 0.04 * np.sin(xx * np.pi * 8.0) - 0.03 * np.abs(yy - 0.30)
    arr[:, :, :3] = np.clip(arr[:, :, :3] * fold[:, :, None], 0, 255)
    out = arr.astype(np.uint8)

    # 精準套回 Konami 原版腰帶／皮帶環／內衣袖／球襪／鞋邊！
    yy_idx = np.arange(h)[:, None]
    xx_idx = np.arange(w)[None, :]
    belt_mask = is_red & (yy_idx < int(h * 0.70))
    sleeve_mask = is_red & (yy_idx >= int(h * 0.70)) & (xx_idx < int(w * 0.50))
    sock_mask = is_red & (yy_idx >= int(h * 0.70)) & (xx_idx >= int(w * 0.50))

    out[belt_mask, :3] = primary
    out[sleeve_mask, :3] = primary
    out[sock_mask, :3] = primary
    out[is_blue, :3] = secondary
    out[is_grey, :3] = (92, 94, 98)
    out[:, :, 3] = 255
    return out


def paint_pro_cap(spec: tuple, orig_arr: np.ndarray) -> np.ndarray:
    """保留 Konami 原版頭盔陰影、耳罩孔、內墊與帽簷底灰，精準染上球隊真實帽色"""
    _, _, primary, secondary, accent, _, _, cap, brim, _ = spec
    h, w = orig_arr.shape[:2]
    _, tmpl_cap = _load_templates()
    tc = np.array(Image.fromarray(tmpl_cap).resize((w, h), Image.LANCZOS))
    r, g, b = tc[:, :, 0].astype(np.float32), tc[:, :, 1].astype(np.float32), tc[:, :, 2].astype(np.float32)
    lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255.0

    # 分離原版頭盔帽上的特殊區塊：
    # 1. 黑洞/耳墊/孔洞 (lum < 0.20) -> 保留深灰黑原樣
    # 2. 灰色帽簷底 (y=130..195, x=135..245 且低飽和度亮灰) -> 保留正宗灰色帽簷底！
    # 3. 原本三道紅線 (r > g + 45) -> 染成與帽身同色（消掉原本近鐵紅條紋）
    maxc = np.maximum(np.maximum(r, g), b)
    minc = np.minimum(np.minimum(r, g), b)
    sat = (maxc - minc) / np.maximum(maxc, 1.0)
    yy = np.arange(h)[:, None]
    xx = np.arange(w)[None, :]

    is_dark = (r < 52) & (g < 52) & (b < 52)
    is_underbrim = (yy >= int(h * 0.52)) & (yy <= int(h * 0.76)) & (xx >= int(w * 0.52)) & (xx <= int(w * 0.96)) & (sat < 0.12) & (lum > 0.35)
    is_brim_front = (yy >= int(h * 0.52)) & (yy <= int(h * 0.76)) & (xx < int(w * 0.52))

    # 計算保留立體陰影的基底亮度（以原本藍帽平均亮度 0.22 為基準）
    shade = np.clip(lum / 0.22, 0.78, 1.12)
    is_red_stripe = (r > g + 35) & (r > b + 35)
    shade[is_red_stripe] = 1.0

    out = np.zeros((h, w, 4), dtype=np.uint8)
    cap_rgb = np.array(cap, dtype=np.float32)
    brim_rgb = np.array(brim, dtype=np.float32)

    body_col = np.clip(cap_rgb[None, None, :] * shade[:, :, None], 0, 255)
    brim_col = np.clip(brim_rgb[None, None, :] * shade[:, :, None], 0, 255)

    out[:, :, :3] = body_col.astype(np.uint8)
    out[is_brim_front, :3] = brim_col[is_brim_front].astype(np.uint8)
    out[is_underbrim, :3] = (128, 130, 134)
    out[is_dark, :3] = tc[is_dark, :3]
    out[:, :, 3] = 255
    return out


def paint_pro_logo(spec: tuple, w: int, h: int) -> np.ndarray:
    """精準對齊 Konami 128x128 Logo UV：
      上半部 (y=4..60)  = 球帽／頭盔正面官方透明隊徽 PNG
      下半部 (y=68..122)= 球衣胸前經典橫幅隊名（粗斜體＋雙色描邊＋立體陰影）
    """
    wordmark, logo_file, primary, secondary, accent, shirt, _, _, _, _ = spec
    ss = 4
    W, H = w * ss, h * ss
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    # 1. 上半部：球帽／頭盔正面官方隊徽（若 PNG 無效則自動繪製職棒經典球帽單字標誌）
    lp = os.path.join(LOGO_DIR, logo_file)
    lg = None
    if os.path.exists(lp) and os.path.getsize(lp) > 500:
        try:
            lg = Image.open(lp).convert("RGBA")
        except Exception:
            lg = None
    if lg is not None:
        bb = lg.getbbox()
        if bb:
            lg = lg.crop(bb)
        bw, bh = int(W * 0.86), int(H * 0.44)
        sc = min(bw / max(lg.width, 1), bh / max(lg.height, 1))
        nw, nh = max(1, int(lg.width * sc)), max(1, int(lg.height * sc))
        lgr = lg.resize((nw, nh), Image.LANCZOS)
        im.alpha_composite(lgr, ((W - nw) // 2, int(H * 0.03) + (bh - nh) // 2))
    else:
        dr_cap = ImageDraw.Draw(im)
        fp_cap = next((p for p in [
            "/System/Library/Fonts/Supplemental/Georgia Bold.ttf",
            "/System/Library/Fonts/Supplemental/Impact.ttf",
            "/System/Library/Fonts/Helvetica.ttc",
        ] if os.path.exists(p)), None)
        cap_ch = wordmark[0].upper()
        f_cap = ImageFont.truetype(fp_cap, int(H * 0.40)) if fp_cap else ImageFont.load_default()
        bb_c = dr_cap.textbbox((0, 0), cap_ch, font=f_cap, stroke_width=10)
        cx = (W - (bb_c[2] - bb_c[0])) // 2 - bb_c[0]
        cy = int(H * 0.04) + (int(H * 0.42) - (bb_c[3] - bb_c[1])) // 2 - bb_c[1]
        dr_cap.text((cx, cy), cap_ch, font=f_cap, fill=(255, 255, 255, 255), stroke_width=10, stroke_fill=primary + (255,))

    # 2. 下半部：胸前橫幅隊名（仿真實職棒球衣胸字，高對比＋雙色外框）
    dr = ImageDraw.Draw(im)
    font_cands = [
        "/System/Library/Fonts/Supplemental/Georgia Bold Italic.ttf",
        "/System/Library/Fonts/Supplemental/Impact.ttf",
        "/System/Library/Fonts/Supplemental/Arial Bold Italic.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
    ]
    fp = next((p for p in font_cands if os.path.exists(p)), None)
    # 根據字數自動縮放字級，塞滿橫幅區域 (x=6%..94%, y=55%..95%)
    target_w = int(W * 0.88)
    target_h = int(H * 0.36)
    fsz = int(H * 0.34)
    font = ImageFont.truetype(fp, fsz) if fp else ImageFont.load_default()
    sw = max(4, fsz // 14)
    bb = dr.textbbox((0, 0), wordmark, font=font, stroke_width=sw)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    if tw > target_w or th > target_h:
        ratio = min(target_w / max(tw, 1), target_h / max(th, 1))
        fsz = max(24, int(fsz * ratio))
        font = ImageFont.truetype(fp, fsz) if fp else ImageFont.load_default()
        sw = max(4, fsz // 14)
        bb = dr.textbbox((0, 0), wordmark, font=font, stroke_width=sw)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]

    tx = (W - tw) // 2 - bb[0]
    ty = int(H * 0.56) + (target_h - th) // 2 - bb[1]

    # 若主色太淺則用深色描邊，反之用亮色描邊（確保在白／奶油球衣上超清晰！）
    fg = primary
    st = secondary if sum(abs(a - b) for a, b in zip(primary, secondary)) > 120 else (255, 255, 255)
    # 若球衣本身是黃色（中信兄弟），胸字用深藍配白邊
    if shirt[0] > 230 and shirt[1] > 195 and shirt[2] < 80:
        fg, st = (14, 34, 88), (255, 255, 255)
    # 柔和立體陰影 + 描邊主字
    dr.text((tx + 5, ty + 5), wordmark, font=font, fill=(0, 0, 0, 120))
    dr.text((tx, ty), wordmark, font=font, fill=fg + (255,), stroke_width=sw, stroke_fill=st + (255,))

    return np.array(im.resize((w, h), Image.LANCZOS))


def paint_pro_catcher(spec: tuple, orig_arr: np.ndarray) -> np.ndarray:
    """保留捕手護具原版 3D 光影與皮革皺褶，將護具色調轉為球隊主色系"""
    _, _, primary, _, _, _, _, _, _, _ = spec
    rgb = orig_arr[:, :, :3].astype(np.float32) / 255.0
    lum = 0.299 * rgb[:, :, 0] + 0.587 * rgb[:, :, 1] + 0.114 * rgb[:, :, 2]
    pr = np.array(primary, dtype=np.float32) / 255.0
    tinted = np.clip(pr[None, None, :] * np.clip(lum / 0.45, 0.15, 1.55)[:, :, None], 0.0, 1.0)
    out = orig_arr.copy()
    out[:, :, :3] = np.clip((rgb * 0.25 + tinted * 0.75) * 255.0, 0, 255).astype(np.uint8)
    return out


def patch_single_uniform_chk(ubody: bytes, team_name: str) -> tuple[bytes, int]:
    """套用高品質 3D 球衣、球帽、Logo 與捕手護具至單一 PU_D_XXXXX.CHK（含全層 Mipmap）"""
    spec = PRO_UNI_SPECS[team_name]
    ubuf = bytearray(ubody)
    changed = 0
    for t, toff in txlib.locate(ubody):
        if t["fmt"] != 75:
            continue
        nm = t["name"].lower()
        if "uni_" in nm or "_jersey" in nm or "_body" in nm:
            arr = paint_pro_uni(spec, t["w"], t["h"])
        elif "cap_" in nm or "_cap" in nm:
            orig = txlib.decode_bc7(ubody, t, toff)
            arr = paint_pro_cap(spec, orig)
        elif ("logo" in nm or "ogo_" in nm or "_met" in nm) and t["w"] >= 64:
            arr = paint_pro_logo(spec, t["w"], t["h"])
        elif ("cher_" in nm or "catcher" in nm) and t["w"] >= 128:
            orig = txlib.decode_bc7(ubody, t, toff)
            arr = paint_pro_catcher(spec, orig)
        else:
            continue
        blob = cpbl_assets.encode_bc7_swizzle(arr, t, orig_body=ubody)
        assert len(blob) == t["blob"]
        ubuf[toff : toff + t["blob"]] = blob
        changed += 1
    return bytes(ubuf), changed


def render_preview_sheet(out_png: str):
    """產出 36 隊（中職 6 + MLB 30）高品質球衣＋帽徽＋胸字預覽總覽圖"""
    teams = list(PRO_UNI_SPECS.keys())
    cols = 6
    rows = (len(teams) + cols - 1) // cols
    cw, ch, pad = 260, 175, 10
    sheet = Image.new("RGB", (cols * (cw + pad) + pad, rows * (ch + pad) + pad + 40), (22, 26, 34))
    dr = ImageDraw.Draw(sheet)
    fp = next((p for p in ["/System/Library/Fonts/STHeiti Medium.ttc", "/Library/Fonts/Arial Unicode.ttf"] if os.path.exists(p)), None)
    f_hdr = ImageFont.truetype(fp, 22) if fp else ImageFont.load_default()
    f_lbl = ImageFont.truetype(fp, 15) if fp else ImageFont.load_default()
    dr.text((pad, 8), "實況野球 2026 — 36 隊（中職 6 + MLB 30）重製版 3D 球衣＋官方帽徽／胸字預覽", fill=(255, 220, 110), font=f_hdr)

    for i, tn in enumerate(teams):
        spec = PRO_UNI_SPECS[tn]
        uni = Image.fromarray(paint_pro_uni(spec, 512, 256)).resize((155, 80), Image.LANCZOS)
        cap = Image.fromarray(paint_pro_cap(spec, np.zeros((256, 256, 4), dtype=np.uint8))).resize((80, 80), Image.LANCZOS)
        lg = Image.fromarray(paint_pro_logo(spec, 128, 128)).resize((80, 80), Image.LANCZOS)
        r, c = divmod(i, cols)
        x = pad + c * (cw + pad)
        y = 42 + pad + r * (ch + pad)
        dr.rectangle([x, y, x + cw, y + ch], fill=(38, 44, 56))
        sheet.paste(uni, (x + 6, y + 6))
        sheet.paste(cap, (x + 170, y + 6))
        # Logo 貼在深灰底上方便看清楚白邊與胸字
        bg_lg = Image.new("RGBA", (80, 80), (62, 68, 80, 255))
        bg_lg.alpha_composite(lg)
        sheet.paste(bg_lg.convert("RGB"), (x + 6, y + 90))
        dr.text((x + 94, y + 118), tn, fill=(240, 244, 250), font=f_lbl)
        dr.text((x + 94, y + 140), spec[0], fill=(180, 200, 225), font=f_lbl)

    sheet.save(out_png)
    print(f"Saved 36-team pro uniform preview: {out_png}")


if __name__ == "__main__":
    render_preview_sheet("/Users/wayne/.gemini/antigravity/brain/a3050436-a99f-4d6f-b29d-0d23d9a116e2/pro_uniforms_36_preview.png")
