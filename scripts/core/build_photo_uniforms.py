#!/usr/bin/env python3
"""
build_photo_uniforms.py — 將 36 隊（MLB 30 + 中職 6）核准的官方主客場球衣棚拍照片
直接映射轉製為實況野球 2026-2027 球員 3D 球衣貼圖（PU_D_*.CHK）：
  - UNIFORM_uni_*.tsr    (512x256 BC7) ← 官方【主場】棚拍照片真實布料、條紋、滾邊與紐扣
  - UNIFORM_jersey_*.tsr (512x256 BC7) ← 官方【客場】棚拍照片真實布料、條紋、滾邊與紐扣
  - UNIFORM_logo_*.tsr   (128x128 BC7) ← 上半：官方透明隊徽（帽/頭盔正面）；下半：直接從官方主場球衣擷取的真實胸前字樣/隊徽
  - UNIFORM_cap_*.tsr    (256x256 BC7) ← 保留原版頭盔陰影與耳罩細節，依球隊真實配色上色
  - UNIFORM_catcher_*.tsr(256x256 BC7) ← 保留原版捕手護具光影，依球隊主色轉染
直接寫入 S2Arm_Stadium_Mod 的 RES00.RDI / RES10.RDB，含全 36 隊（修正紅襪 PU_D_03112.CHK 等漏裝球衣）。
"""
import glob
import os
import shutil
import struct
import sys
import time
import zlib
from collections import deque

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

WORK_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, WORK_DIR)

import build_cpbl_mod
import cpbl_assets
import mlb_rosters
import pro_uniforms
import rdblib
import txlib

REF_ROOT = "/Volumes/威中Mac/Switch模擬器相關/重做實況野球/官方球衣參考圖"
MLB_PHOTO_DIR = os.path.join(REF_ROOT, "MLB")
CPBL_PHOTO_DIR = os.path.join(REF_ROOT, "CPBL")
LOGO_DIR = "/Volumes/威中Mac/Switch模擬器相關/拆包遊戲/pawapuro2026/work/team_logos"
UNI_REF_DIR = "/Volumes/威中Mac/Switch模擬器相關/拆包遊戲/pawapuro2026/work/uni_ref"
MOD_DIR = "/Volumes/威中Mac/本地switch/games/2026-2027/mods/S2Arm_Stadium_Mod/romfs/cdvdroot"
MOD_RDI = os.path.join(MOD_DIR, "RES00.RDI")
MOD_RDB = os.path.join(MOD_DIR, "RES10.RDB")
PREVIEW_PNG = os.path.join(REF_ROOT, "36隊實寫3D球衣貼圖總覽.png")

# 36 隊對應：zh_name -> (tid, photo_dir, slug)
TEAM_MAP = {
    # 中職 6 隊 (CPBL)
    "樂天桃猿":       (3034, CPBL_PHOTO_DIR, "monkeys"),
    "富邦悍將":       (3001, CPBL_PHOTO_DIR, "fubon"),
    "統一7-ELEVEn獅": (3003, CPBL_PHOTO_DIR, "unilions"),
    "中信兄弟":       (3026, CPBL_PHOTO_DIR, "brothers"),
    "味全龍":         (3004, CPBL_PHOTO_DIR, "wdragons"),
    "台鋼雄鷹":       (3012, CPBL_PHOTO_DIR, "tsghawks"),
}

MLB_SLUGS = {
    "洛杉磯道奇": "dodgers",
    "紐約洋基": "yankees",
    "波士頓紅襪": "red-sox",
    "休士頓太空人": "astros",
    "聖地牙哥教士": "padres",
    "紐約大都會": "mets",
    "費城費城人": "phillies",
    "亞特蘭大勇士": "braves",
    "巴爾的摩金鶯": "orioles",
    "芝加哥小熊": "cubs",
    "德州遊騎兵": "rangers",
    "西雅圖水手": "mariners",
    "多倫多藍鳥": "blue-jays",
    "克里夫蘭守護者": "guardians",
    "密爾瓦基釀酒人": "brewers",
    "亞利桑那響尾蛇": "diamondbacks",
    "明尼蘇達雙城": "twins",
    "堪薩斯市皇家": "royals",
    "底特律老虎": "tigers",
    "舊金山巨人": "giants",
    "坦帕灣光芒": "rays",
    "辛辛那提紅人": "reds",
    "聖路易紅雀": "cardinals",
    "匹茲堡海盜": "pirates",
    "洛杉磯天使": "angels",
    "邁阿密馬林魚": "marlins",
    "華盛頓國民": "nationals",
    "奧克蘭運動家": "athletics",
    "科羅拉多洛磯": "rockies",
    "芝加哥白襪": "white-sox",
}

for tm in mlb_rosters.MLB_TEAMS:
    TEAM_MAP[tm["zh"]] = (tm["tid"], MLB_PHOTO_DIR, MLB_SLUGS[tm["zh"]])

_TMPL_UNI = np.array(Image.open(os.path.join(UNI_REF_DIR, "PU_D_00000_00_512x256.png")).convert("RGBA"))
_TMPL_CAP = np.array(Image.open(os.path.join(UNI_REF_DIR, "PU_D_01516_04_256x256.png")).convert("RGBA"))


def find_photo(photo_dir: str, slug: str, side: str) -> str:
    hits = sorted(glob.glob(os.path.join(photo_dir, f"{slug}_{side}.*")))
    if not hits:
        raise FileNotFoundError(f"Missing photo for {slug} {side} in {photo_dir}")
    return hits[0]


def load_jersey_rgb_and_mask(path: str):
    """載入棚拍球衣並以邊緣連通洪水填充分離白底，回傳 (rgb_arr, fg_mask, bbox)。
    特別處理樂天桃猿雙件疊放圖：自動只裁取前景左側那一件主體。"""
    im = Image.open(path).convert("RGBA")
    bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
    rgb_im = Image.alpha_composite(bg, im).convert("RGB")
    # 樂天桃猿是兩件球衣（正面+背面）並排，取左 58% 主體正面
    if "monkeys_" in os.path.basename(path):
        w, h = rgb_im.size
        rgb_im = rgb_im.crop((0, 0, int(w * 0.59), h))
    # 台鋼雄鷹右上角有獨立 logo 浮水印，裁掉上方 16% 避開
    if "tsghawks_" in os.path.basename(path):
        w, h = rgb_im.size
        rgb_im = rgb_im.crop((0, int(h * 0.16), w, int(h * 0.90)))
    # 統一縮到合理處理尺寸加速 flood fill
    rgb_im.thumbnail((512, 512), Image.LANCZOS)
    arr = np.array(rgb_im, dtype=np.uint8)
    H, W = arr.shape[:2]

    # 從四邊開始 flood fill 近白像素（容許極淡灰陰影）
    is_near_white = (arr[:, :, 0] > 240) & (arr[:, :, 1] > 240) & (arr[:, :, 2] > 240)
    bg_mask = np.zeros((H, W), dtype=bool)
    q = deque()
    for x in range(W):
        for y in (0, H - 1):
            if is_near_white[y, x] and not bg_mask[y, x]:
                bg_mask[y, x] = True
                q.append((y, x))
    for y in range(H):
        for x in (0, W - 1):
            if is_near_white[y, x] and not bg_mask[y, x]:
                bg_mask[y, x] = True
                q.append((y, x))
    while q:
        cy, cx = q.popleft()
        for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
            if 0 <= ny < H and 0 <= nx < W and not bg_mask[ny, nx] and is_near_white[ny, nx]:
                bg_mask[ny, nx] = True
                q.append((ny, nx))

    fg = ~bg_mask
    ys, xs = np.where(fg)
    if len(xs) == 0:
        return arr, np.ones((H, W), dtype=bool), (0, 0, W, H)
    x0, x1 = int(xs.min()), int(xs.max()) + 1
    y0, y1 = int(ys.min()), int(ys.max()) + 1
    return arr, fg, (x0, y0, x1, y1)


def sample_base_color(arr: np.ndarray, fg: np.ndarray, bbox: tuple) -> tuple[int, int, int]:
    """從球衣下擺素色布料區域取中位數 RGB 作為真實主布色（避開胸字與鈕扣）"""
    x0, y0, x1, y1 = bbox
    bw, bh = x1 - x0, y1 - y0
    sx0 = x0 + int(bw * 0.28)
    sx1 = x0 + int(bw * 0.72)
    sy0 = y0 + int(bh * 0.62)
    sy1 = y0 + int(bh * 0.84)
    sub = arr[sy0:sy1, sx0:sx1]
    sub_fg = fg[sy0:sy1, sx0:sx1]
    pix = sub[sub_fg]
    if len(pix) < 30:
        pix = arr[fg]
    med = np.median(pix, axis=0)
    return (int(med[0]), int(med[1]), int(med[2]))


def extract_torso_tile(arr: np.ndarray, fg: np.ndarray, bbox: tuple, base_rgb: tuple, tw: int, th: int) -> Image.Image:
    """從真實球衣擷取布料條紋／織紋／滾邊片段，鋪成無縫的球衣上衣貼圖"""
    x0, y0, x1, y1 = bbox
    bw, bh = x1 - x0, y1 - y0
    # 取球衣軀幹下中段 (y=54%..85%, x=28%..72%) — 避開斜角袖子與大面積胸字，保留真實條紋、布紋、滾邊與紐扣
    cx0 = x0 + int(bw * 0.28)
    cx1 = x0 + int(bw * 0.72)
    cy0 = y0 + int(bh * 0.56)
    cy1 = y0 + int(bh * 0.84)
    crop = arr[cy0:cy1, cx0:cx1].copy()
    crop_fg = fg[cy0:cy1, cx0:cx1]
    # 背景像素補真實底色
    crop[~crop_fg] = base_rgb
    # 若太暗的標籤 (下擺 Nike/MLB patch) 在右下角，稍微避開最底部
    patch = Image.fromarray(crop)
    # 水平鏡像並排增加 UV 周長上的自然連續性，不壓縮條紋寬度
    pw, ph = patch.size
    mir = patch.transpose(Image.FLIP_LEFT_RIGHT)
    strip = Image.new("RGB", (pw * 2, ph), base_rgb)
    strip.paste(patch, (0, 0))
    strip.paste(mir, (pw, 0))
    # 稍微提亮並保持真實布色對比
    return strip.resize((tw, th), Image.LANCZOS)


def paint_photo_uni(photo_path: str, spec: tuple, w: int, h: int, is_away: bool = False) -> tuple[np.ndarray, tuple]:
    """用官方棚拍照片真實布料貼圖 + Konami 原版腰帶／皮帶環／內衣／球襪遮罩繪製 512x256 球衣 UV"""
    _, _, primary, secondary, accent, _, _, _, _, _ = spec
    arr, fg, bbox = load_jersey_rgb_and_mask(photo_path)
    base_rgb = sample_base_color(arr, fg, bbox)

    t_arr = np.array(Image.fromarray(_TMPL_UNI).resize((w, h), Image.NEAREST))
    tr, tg, tb = t_arr[:, :, 0].astype(int), t_arr[:, :, 1].astype(int), t_arr[:, :, 2].astype(int)
    is_red = (tr > 170) & (tg < 70) & (tb < 70)
    is_blue = (tb > 80) & (tr < 50) & (tg < 70)
    is_grey = (tr > 65) & (tr < 140) & (np.abs(tr - tg) < 15) & (np.abs(tr - tb) < 15)

    y_split = int(h * 0.52)
    shirt_tile = extract_torso_tile(arr, fg, bbox, base_rgb, w, y_split)

    # 褲子：主場用球衣同底色（若黃色/深色主場如中信兄弟，褲子維持白色更真實）；
    # 客場深色球衣搭淺灰球褲，灰色客場搭同灰球褲
    lum = 0.299 * base_rgb[0] + 0.587 * base_rgb[1] + 0.114 * base_rgb[2]
    if is_away and lum < 110:
        pants_rgb = (212, 214, 218)
    elif (not is_away) and (base_rgb[0] > 215 and base_rgb[1] > 165 and base_rgb[2] < 90):
        # 黃衫軍（中信兄弟）白褲
        pants_rgb = (244, 245, 248)
    else:
        pants_rgb = base_rgb

    im = Image.new("RGBA", (w, h), pants_rgb + (255,))
    im.paste(shirt_tile, (0, 0))

    # 細緻衣褶陰影
    out = np.array(im, dtype=np.float32)
    yy = np.linspace(0, 1, h)[:, None]
    out[:, :, :3] = np.clip(out[:, :, :3] * (1.0 - 0.03 * np.abs(yy - 0.30))[:, :, None], 0, 255)
    out = out.astype(np.uint8)

    # 套回 Konami 原版腰帶／皮帶環／內衣袖／球襪／鞋邊遮罩
    yy_idx = np.arange(h)[:, None]
    xx_idx = np.arange(w)[None, :]
    belt_mask = is_red & (yy_idx < int(h * 0.70))
    sleeve_mask = is_red & (yy_idx >= int(h * 0.74)) & (xx_idx < int(w * 0.50))
    sock_mask = is_red & (yy_idx >= int(h * 0.74)) & (xx_idx >= int(w * 0.55))
    buckle_mask = is_blue

    out[belt_mask, :3] = primary
    out[sleeve_mask, :3] = primary
    out[sock_mask, :3] = primary
    out[buckle_mask, :3] = (18, 18, 22)
    out[is_grey, :3] = (92, 92, 98)

    # 腰帶環保留褲子顏色，讓腰帶看起來像穿在褲子裡
    dr = ImageDraw.Draw(Image.fromarray(out))
    # 領口微滾邊增強立體感
    out_im = Image.fromarray(out)
    dr = ImageDraw.Draw(out_im)
    c_line = [(0, int(h * 0.07)), (int(w * 0.25), int(h * 0.15)), (int(w * 0.50), int(h * 0.07)), (w, int(h * 0.07))]
    dr.line(c_line, fill=primary + (255,), width=max(2, h // 95))
    return np.array(out_im), base_rgb


def extract_chest_wordmark(home_photo_path: str, base_rgb: tuple) -> Image.Image | None:
    """直接從官方主場球衣棚拍照片擷取胸前真實隊名／隊徽（去除布料底色）"""
    arr, fg, bbox = load_jersey_rgb_and_mask(home_photo_path)
    x0, y0, x1, y1 = bbox
    bw, bh = x1 - x0, y1 - y0
    # 胸前區域：x=18%..82%, y=18%..56%
    cx0 = x0 + int(bw * 0.18)
    cx1 = x0 + int(bw * 0.82)
    cy0 = y0 + int(bh * 0.19)
    cy1 = y0 + int(bh * 0.54)
    sub = arr[cy0:cy1, cx0:cx1].astype(np.float32)
    sub_fg = fg[cy0:cy1, cx0:cx1]
    base = np.array(base_rgb, dtype=np.float32)

    # 計算每像素與布料底色的色差
    diff = np.linalg.norm(sub - base[None, None, :], axis=2)
    # 避免細條紋與布褶灰影被誤留：需要顯著色差（門檻依底色亮度自動調整）
    lum = 0.299 * base[0] + 0.587 * base[1] + 0.114 * base[2]
    thr = 56.0 if lum > 170 else 48.0
    mask = (diff > thr) & sub_fg

    # 簡單 3x3 開運算濾掉 1px 細條紋與雜訊點
    m_im = Image.fromarray((mask * 255).astype(np.uint8))
    m_im = m_im.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(3))
    m_arr = np.array(m_im) > 128

    ys, xs = np.where(m_arr)
    if len(xs) < 120:
        return None
    mx0, mx1 = int(xs.min()), int(xs.max()) + 1
    my0, my1 = int(ys.min()), int(ys.max()) + 1
    if (mx1 - mx0) < 20 or (my1 - my0) < 12:
        return None

    # 柔和 alpha 遮罩
    alpha = np.clip((diff - (thr - 18.0)) / 30.0, 0.0, 1.0)
    alpha[~m_arr] = 0.0
    rgba = np.zeros((sub.shape[0], sub.shape[1], 4), dtype=np.uint8)
    rgba[:, :, :3] = np.clip(sub, 0, 255).astype(np.uint8)
    rgba[:, :, 3] = np.clip(alpha * 255.0, 0, 255).astype(np.uint8)
    return Image.fromarray(rgba).crop((mx0, my0, mx1, my1))


def paint_photo_logo(team_name: str, home_photo_path: str, base_rgb: tuple, spec: tuple, w: int, h: int) -> np.ndarray:
    """UNIFORM_logo_*.tsr (128x128)，1:1 對齊 Konami 原版 PU_D_01516_08 (BlueWave) 大比例高對比排版：
      - 上半部 (y=2..62, 最寬 92%)：官方高解析透明隊徽 PNG（球帽＋打擊頭盔正面清晰顯眼！）
      - 下半部 (y=66..124, 最寬 94%)：清晰水平置中雙色描邊職棒胸前隊名（絕不裁切歪斜、絕不消失！）"""
    wordmark, logo_file, primary, secondary, _, shirt, _, _, _, _ = spec
    W, H = 512, 512
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    # 1. 上半部：官方高解析透明隊徽 PNG — 放大至對齊原版 BW 比例 (x=4%..96%, y=2%..48%)
    lpath = os.path.join(LOGO_DIR, logo_file)
    if os.path.exists(lpath):
        lg = Image.open(lpath).convert("RGBA")
        bb = lg.getbbox()
        if bb:
            lg = lg.crop(bb)
        sc = min(W * 0.86 / max(lg.width, 1), H * 0.44 / max(lg.height, 1))
        nw, nh = max(1, int(lg.width * sc)), max(1, int(lg.height * sc))
        im.alpha_composite(lg.resize((nw, nh), Image.LANCZOS), ((W - nw) // 2, int(H * 0.02) + (int(H * 0.45) - nh) // 2))

    # 2. 下半部：高對比清晰水平胸前隊名（確保球衣正面胸字如 Brothers / RED SOX / Dodgers 一眼看清！）
    dr = ImageDraw.Draw(im)
    font_cands = [
        "/System/Library/Fonts/Supplemental/Georgia Bold Italic.ttf",
        "/System/Library/Fonts/Supplemental/Impact.ttf",
        "/System/Library/Fonts/Supplemental/Arial Bold Italic.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
    ]
    fp = next((p for p in font_cands if os.path.exists(p)), None)
    target_w = int(W * 0.94)
    target_h = int(H * 0.42)
    fsz = int(H * 0.36)
    font = ImageFont.truetype(fp, fsz) if fp else ImageFont.load_default()
    sw = max(8, fsz // 11)
    bb = dr.textbbox((0, 0), wordmark, font=font, stroke_width=sw)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    if tw > target_w or th > target_h:
        ratio = min(target_w / max(tw, 1), target_h / max(th, 1))
        fsz = max(28, int(fsz * ratio))
        font = ImageFont.truetype(fp, fsz) if fp else ImageFont.load_default()
        sw = max(6, fsz // 11)
        bb = dr.textbbox((0, 0), wordmark, font=font, stroke_width=sw)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]

    tx = (W - tw) // 2 - bb[0]
    ty = int(H * 0.52) + (target_h - th) // 2 - bb[1]

    # 高對比雙色描邊（黃衫軍中信兄弟深藍配白邊；白／灰衣深主色配亮邊）
    fg = primary
    if base_rgb[0] > 210 and base_rgb[1] > 160 and base_rgb[2] < 95:
        fg, st = (14, 34, 88), (255, 255, 255)
    else:
        st = (255, 255, 255) if (0.299 * fg[0] + 0.587 * fg[1] + 0.114 * fg[2]) < 130 else (18, 22, 30)
        if secondary and sum(abs(a - b) for a, b in zip(fg, secondary)) > 170 and (0.299 * secondary[0] + 0.587 * secondary[1] + 0.114 * secondary[2]) > 150:
            st = secondary

    # 柔和立體陰影 + 粗外框 + 主字
    dr.text((tx + 6, ty + 6), wordmark, font=font, fill=(0, 0, 0, 150))
    dr.text((tx, ty), wordmark, font=font, fill=fg + (255,), stroke_width=sw, stroke_fill=st + (255,))
    return np.array(im.resize((w, h), Image.LANCZOS))


def patch_chk_with_photos(ubody: bytes, team_name: str, home_path: str, away_path: str) -> tuple[bytes, int, dict]:
    spec = pro_uniforms.PRO_UNI_SPECS[team_name]
    ubuf = bytearray(ubody)
    changed = 0
    preview = {}
    home_base_rgb = spec[5]

    for t, toff in txlib.locate(ubody):
        if t["fmt"] != 75:
            continue
        nm = t["name"].lower()
        if "uni_" in nm or "_body" in nm:
            arr, home_base_rgb = paint_photo_uni(home_path, spec, t["w"], t["h"], is_away=False)
            preview["home"] = arr
        elif "_jersey" in nm:
            arr, _ = paint_photo_uni(away_path, spec, t["w"], t["h"], is_away=True)
            preview["away"] = arr
        elif "cap_" in nm or "_cap" in nm:
            orig = txlib.decode_bc7(ubody, t, toff)
            arr = pro_uniforms.paint_pro_cap(spec, orig)
            preview["cap"] = arr
        elif ("logo" in nm or "ogo_" in nm or "_met" in nm) and t["w"] >= 64:
            arr = paint_photo_logo(team_name, home_path, home_base_rgb, spec, t["w"], t["h"])
            preview["logo"] = arr
        elif ("cher_" in nm or "catcher" in nm) and t["w"] >= 128:
            orig = txlib.decode_bc7(ubody, t, toff)
            arr = pro_uniforms.paint_pro_catcher(spec, orig)
        else:
            continue
        blob = cpbl_assets.encode_bc7_swizzle(arr, t, orig_body=ubody)
        assert len(blob) == t["blob"]
        ubuf[toff : toff + t["blob"]] = blob
        changed += 1
    return bytes(ubuf), changed, preview


def render_preview(previews: list, out_png: str):
    cols = 6
    rows = (len(previews) + cols - 1) // cols
    cw, ch, pad = 260, 180, 10
    sheet = Image.new("RGB", (cols * (cw + pad) + pad, rows * (ch + pad) + pad + 48), (22, 26, 34))
    dr = ImageDraw.Draw(sheet)
    fp = next((p for p in ["/System/Library/Fonts/PingFang.ttc", "/System/Library/Fonts/STHeiti Medium.ttc"] if os.path.exists(p)), None)
    f_hdr = ImageFont.truetype(fp, 24) if fp else ImageFont.load_default()
    f_lbl = ImageFont.truetype(fp, 14) if fp else ImageFont.load_default()
    dr.text((pad, 10), "實況野球 2026 — 36 隊（中職 6 + MLB 30）官方棚拍實寫 3D 球衣貼圖總覽（已套用胸字＋主客場布料）", fill=(255, 220, 110), font=f_hdr)

    for i, (tn, fn, pv) in enumerate(previews):
        r, c = divmod(i, cols)
        x = pad + c * (cw + pad)
        y = 48 + pad + r * (ch + pad)
        dr.rectangle([x, y, x + cw, y + ch], fill=(38, 44, 56))
        if "home" in pv:
            im_h = Image.fromarray(pv["home"]).resize((120, 62), Image.LANCZOS)
            sheet.paste(im_h, (x + 6, y + 6))
        if "away" in pv:
            im_a = Image.fromarray(pv["away"]).resize((120, 62), Image.LANCZOS)
            sheet.paste(im_a, (x + 132, y + 6))
        if "cap" in pv:
            im_c = Image.fromarray(pv["cap"]).resize((64, 64), Image.LANCZOS)
            sheet.paste(im_c, (x + 6, y + 74))
        if "logo" in pv:
            im_l = Image.fromarray(pv["logo"]).resize((78, 78), Image.LANCZOS)
            bg = Image.new("RGBA", (78, 78), (92, 98, 112, 255))
            bg.alpha_composite(im_l)
            sheet.paste(bg.convert("RGB"), (x + 76, y + 74))
        dr.text((x + 6, y + 154), f"{tn}  ({fn})", fill=(238, 242, 248), font=f_lbl)

    sheet.save(out_png)
    print(f"Saved preview -> {out_png} {sheet.size}")


def main():
    t0 = time.time()
    clean_rdi = build_cpbl_mod.RepackRdiIndex()

    with open(MOD_RDI, "rb") as f:
        rdi_raw = f.read()
    bak_rdi = MOD_RDI + f".bak_before_photouni_{int(time.time())}"
    shutil.copy2(MOD_RDI, bak_rdi)
    print(f"Backed up RES00.RDI -> {bak_rdi}")

    rdi_dec = bytearray(rdblib.crypt_bytes(rdi_raw, rdblib.RDI_KEY))
    flag3 = struct.unpack_from("<I", rdi_dec, 12)[0]
    fcnt = struct.unpack_from("<I", rdi_dec, 16)[0]
    t2cnt = struct.unpack_from("<I", rdi_dec, 36)[0]
    off = 48 + (16 if flag3 == 2 else 8)
    name_offs = struct.unpack_from(f"<{fcnt}I", rdi_dec, off)
    entries_off = off + fcnt * 4
    names_base = entries_off + fcnt * 9 + t2cnt * 8
    n2i = {rdi_dec[names_base + no : rdi_dec.index(b"\x00", names_base + no)].decode("ascii", "ignore"): i for i, no in enumerate(name_offs)}

    patched = {}
    previews = []
    for tn, (tid, pdir, slug) in TEAM_MAP.items():
        fn = f"PU_D_{tid:05d}.CHK"
        if fn not in n2i:
            print(f"  SKIP {tn}: {fn} not in RDI")
            continue
        hp = find_photo(pdir, slug, "home")
        ap = find_photo(pdir, slug, "away")
        try:
            orig_hdr, ubody = clean_rdi.read_chk(fn)
        except Exception as e:
            # Fallback: try reading directly from live mod RES10.RDB if already present
            idx = n2i[fn]
            gsec, dec_sz, flg = struct.unpack_from("<IIB", rdi_dec, entries_off + idx * 9)
            if gsec >= rdblib.RES10_SECTOR_BASE and flg in (0x00, 0x20):
                lsec = gsec - rdblib.RES10_SECTOR_BASE
                with open(MOD_RDB, "rb") as f:
                    f.seek(lsec * 0x200)
                    enc = f.read(dec_sz + 0x800)
                raw = rdblib.crypt_bytes(enc, rdblib.RDI_KEY ^ rdblib.generate_key(fn))
                orig_hdr = raw[:0x20]
                comp_sz = struct.unpack_from("<I", raw, 0x18)[0]
                ubody = zlib.decompress(raw[0x20 : 0x20 + comp_sz])
            else:
                print(f"  SKIP {tn} ({fn}): {e}", flush=True)
                continue
        new_body, changed, pv = patch_chk_with_photos(ubody, tn, hp, ap)
        patched[fn] = (orig_hdr, new_body)
        previews.append((tn, fn, pv))
        print(f"  OK {tn:14s} -> {fn} ({changed} tex, home={os.path.basename(hp)}, away={os.path.basename(ap)})", flush=True)

    # 寫入 preview 總覽圖
    render_preview(previews, PREVIEW_PNG)

    # 寫入 S2Arm_Stadium_Mod RES10.RDB + RES00.RDI
    with open(MOD_RDB, "r+b") as rdb_f:
        rdb_f.seek(0, os.SEEK_END)
        for chk_name, (orig_hdr, new_body) in patched.items():
            idx = n2i[chk_name]
            hdr = bytearray(orig_hdr)
            cur = rdb_f.tell()
            pad = (0x200 - (cur % 0x200)) % 0x200
            if pad:
                rdb_f.write(b"\x00" * pad)
                cur += pad
            local_sector = cur // 0x200
            global_sector = rdblib.RES10_SECTOR_BASE + local_sector
            comp = zlib.compress(new_body, 6)
            struct.pack_into("<I", hdr, 0x18, len(comp))
            struct.pack_into("<I", hdr, 0x1C, local_sector)
            slot = bytes(hdr) + comp
            if len(slot) % 4:
                slot += b"\x00" * (4 - len(slot) % 4)
            dec_size = (len(new_body) + 3) & ~3
            enc_slot = rdblib.crypt_bytes(slot, rdblib.RDI_KEY ^ rdblib.generate_key(chk_name))
            rdb_f.write(enc_slot)
            rem_pad = (0x200 - (len(enc_slot) % 0x200)) % 0x200
            if rem_pad:
                rdb_f.write(b"\x00" * rem_pad)
            struct.pack_into("<IIB", rdi_dec, entries_off + idx * 9, global_sector, dec_size, 0x20)

    tmp_rdi = MOD_RDI + ".tmp"
    with open(tmp_rdi, "wb") as f:
        f.write(rdblib.crypt_bytes(bytes(rdi_dec), rdblib.RDI_KEY))
    os.replace(tmp_rdi, MOD_RDI)

    print(f"\nDONE! Patched {len(patched)}/36 teams into S2Arm_Stadium_Mod in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
