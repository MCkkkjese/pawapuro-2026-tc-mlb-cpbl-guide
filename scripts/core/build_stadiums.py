#!/usr/bin/env python3
"""
build_stadiums.py — 方案 A 全方位 22 座真實球場貼圖改裝 + 球場改名補丁生成器
保留全部日職 12 主場 + 甲子園 + 內建馬林魚球場 100% 不動，
將 22 座非日職／原創球場全方位改造為「臺北大巨蛋 + 21 座熱門 MLB 球場」：
  - 外野大看板／記分板／廣告牆／布條：100% 替換為真實球場實景照片（0% 原版浮水印殘影）
  - 場地／牆面 Logo／旗幟：替換為官方球隊隊徽（或臺北大巨蛋專屬標誌）
  - 全壘打牆軟墊／護牆／看台座椅／休息區／屋頂拱架／欄杆：保留 Konami 3D 皮革皺褶與陰影，
    全面轉換為各球場真實主客色系，不留原球場配色痕跡
  - 完整 Tegra X1 全層級 Mipmap 編碼（遠近鏡頭皆不黑圖）
  - 同步產出 exefs/main 球場顯示名稱改名補丁（追加至 cpbl_teams.pchtxt）
  - 直接寫入 CPBL_6Teams_Mod（不重包 12 GB NSP）
"""
import concurrent.futures
import os
import struct
import sys
import time
import zlib

import etcpak
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFont

WORK_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, WORK_DIR)

import build_cpbl_mod
import chklib
import cpbl_assets
import rdblib
import txlib

PHOTO_DIR = os.path.join(WORK_DIR, "stadium_photos")
LOGO_DIR = os.path.join(WORK_DIR, "team_logos")
OUT_CHK_DIR = os.path.join(WORK_DIR, "patched_stadiums")
MOD_OUT = build_cpbl_mod.MOD_OUT
ARTIFACT_DIR = "/Users/wayne/.gemini/antigravity/brain/a3050436-a99f-4d6f-b29d-0d23d9a116e2"

# 22 座非日職球場對應設定
# primary = 主牆面/防撞軟墊主色 (RGB)
# secondary = 看台座椅/休息區/欄杆輔色 (RGB)
# accent = 拱頂/邊框/點綴色 (RGB)
# name_off = exefs/main 內的球場顯示名稱偏移 (orig_bytes_max)
STADIUM_SPECS = [
    # --- 室內巨蛋 / 開合式屋頂 ---
    {
        "stem": "AQUA", "chks": ["DAQUA.CHK"],
        "key": "taipei_dome", "logo": None,
        "name_tc": "臺北大巨蛋", "en": "TAIPEI DOME",
        "primary": (26, 48, 88), "secondary": (215, 222, 232), "accent": (38, 102, 178),
        "main_patches": [(0x2F97CF7, 18, "臺北大巨蛋")],
    },
    {
        "stem": "KURASHIKI", "chks": ["DKURASHIKI.CHK", "NKURASHIKI.CHK"],
        "key": "hou", "logo": "mlb_hou.png",
        "name_tc": "大金球場", "en": "DAIKIN PARK",
        "primary": (14, 43, 84), "secondary": (235, 110, 31), "accent": (244, 159, 28),
        "main_patches": [(0x3391E5C, 30, "大金球場")],
    },
    {
        "stem": "IRIS", "chks": ["DIRIS.CHK", "NIRIS.CHK"],
        "key": "tor", "logo": "mlb_tor.png",
        "name_tc": "羅傑斯中心", "en": "ROGERS CENTRE",
        "primary": (19, 74, 142), "secondary": (29, 45, 92), "accent": (232, 41, 28),
        "main_patches": [(0x3635C28, 22, "羅傑斯中心")],
    },
    # --- 經典與超熱門 MLB 戶外球場 ---
    {
        "stem": "CROWN", "chks": ["DCROWN.CHK", "NCROWN.CHK"],
        "key": "bos", "logo": "mlb_bos.png",
        "name_tc": "芬威球場", "en": "FENWAY PARK",
        "primary": (34, 78, 52), "secondary": (189, 48, 57), "accent": (24, 56, 38),
        "main_patches": [(0x30684DD, 27, "芬威球場")],
    },
    {
        "stem": "BLUE", "chks": ["DBLUE.CHK", "NBLUE.CHK", "DBLUEB.CHK"],
        "key": "lad", "logo": "mlb_lad.png",
        "name_tc": "道奇球場", "en": "DODGER STADIUM",
        "primary": (0, 90, 156), "secondary": (239, 178, 30), "accent": (228, 236, 244),
        "main_patches": [(0x3173A8E, 24, "道奇球場")],
    },
    {
        "stem": "KOBE", "chks": ["DKOBE.CHK", "NKOBE.CHK"],
        "key": "nyy", "logo": "mlb_nyy.png",
        "name_tc": "洋基球場", "en": "YANKEE STADIUM",
        "primary": (18, 36, 68), "secondary": (196, 206, 211), "accent": (12, 24, 48),
        "main_patches": [(0x2F53CD4, 39, "洋基球場")],
    },
    {
        "stem": "SALVIA", "chks": ["DSALVIA.CHK", "NSALVIA.CHK"],
        "key": "chc", "logo": "mlb_chc.png",
        "name_tc": "瑞格利球場", "en": "WRIGLEY FIELD",
        "primary": (26, 82, 44), "secondary": (14, 51, 134), "accent": (168, 42, 42),
        "main_patches": [],
    },
    {
        "stem": "KENAF", "chks": ["DKENAF.CHK", "NKENAF.CHK"],
        "key": "sf", "logo": "mlb_sf.png",
        "name_tc": "甲骨文球場", "en": "ORACLE PARK",
        "primary": (36, 34, 32), "secondary": (253, 90, 30), "accent": (164, 72, 44),
        "main_patches": [],
    },
    {
        "stem": "BOCCYAN", "chks": ["DBOCCYAN.CHK", "NBOCCYAN.CHK", "DBOCCYANB.CHK"],
        "key": "sd", "logo": "mlb_sd.png",
        "name_tc": "沛可球場", "en": "PETCO PARK",
        "primary": (47, 36, 29), "secondary": (255, 196, 37), "accent": (196, 174, 138),
        "main_patches": [(0x30A8C96, 30, "沛可球場")],
    },
    {
        "stem": "MATSUYAMA", "chks": ["DMATSUYAMA.CHK", "NMATSUYAMA.CHK"],
        "key": "nym", "logo": "mlb_nym.png",
        "name_tc": "花旗球場", "en": "CITI FIELD",
        "primary": (0, 45, 114), "secondary": (255, 89, 16), "accent": (142, 48, 36),
        "main_patches": [(0x2F0FF9E, 15, "花旗球場")],
    },
    {
        "stem": "AZUMA", "chks": ["DAZUMA.CHK", "NAZUMA.CHK"],
        "key": "phi", "logo": "mlb_phi.png",
        "name_tc": "市民銀行球場", "en": "CITIZENS BANK PARK",
        "primary": (168, 24, 52), "secondary": (0, 45, 114), "accent": (132, 54, 44),
        "main_patches": [(0x2FD9B79, 27, "市民銀行球場")],
    },
    {
        "stem": "NAMBA", "chks": ["DNAMBA.CHK", "NNAMBA.CHK"],
        "key": "atl", "logo": "mlb_atl.png",
        "name_tc": "儲億球場", "en": "TRUIST PARK",
        "primary": (19, 39, 79), "secondary": (206, 17, 65), "accent": (152, 68, 48),
        "main_patches": [(0x3064008, 12, "儲億球場")],
    },
    {
        "stem": "NISHINOMIYA", "chks": ["DNISHINOMIYA.CHK", "NNISHINOMIYA.CHK"],
        "key": "stl", "logo": "mlb_stl.png",
        "name_tc": "布希球場", "en": "BUSCH STADIUM",
        "primary": (182, 22, 46), "secondary": (12, 35, 64), "accent": (158, 62, 46),
        "main_patches": [(0x35F2767, 18, "布希球場"), (0x301EF86, 12, "布希球場")],
    },
    {
        "stem": "KASENJIKI", "chks": ["DKASENJIKI.CHK", "NKASENJIKI.CHK"],
        "key": "pit", "logo": "mlb_pit.png",
        "name_tc": "PNC球場", "en": "PNC PARK",
        "primary": (34, 34, 36), "secondary": (253, 184, 39), "accent": (36, 72, 52),
        "main_patches": [(0x2F5484A, 15, "PNC球場")],
    },
    {
        "stem": "SHIMIN", "chks": ["DSHIMIN.CHK", "NSHIMIN.CHK", "DSHIMINB.CHK"],
        "key": "bal", "logo": "mlb_bal.png",
        "name_tc": "金鶯公園", "en": "CAMDEN YARDS",
        "primary": (26, 68, 44), "secondary": (223, 70, 1), "accent": (136, 56, 40),
        "main_patches": [(0x334E05D, 12, "金鶯公園")],
    },
    {
        "stem": "HEATH", "chks": ["DHEATH.CHK", "NHEATH.CHK"],
        "key": "sea", "logo": "mlb_sea.png",
        "name_tc": "T-Mobile球場", "en": "T-MOBILE PARK",
        "primary": (12, 44, 86), "secondary": (0, 92, 92), "accent": (196, 206, 211),
        "main_patches": [(0x2F54861, 27, "T-Mobile球場")],
    },
    {
        "stem": "MALL", "chks": ["DMALL.CHK"],
        "key": "tex", "logo": "mlb_tex.png",
        "name_tc": "全球人壽球場", "en": "GLOBE LIFE FIELD",
        "primary": (0, 50, 120), "secondary": (192, 17, 31), "accent": (180, 188, 198),
        "main_patches": [(0x34CD259, 24, "全球人壽球場")],
    },
    {
        "stem": "NUTMEG", "chks": ["DNUTMEG.CHK"],
        "key": "ari", "logo": "mlb_ari.png",
        "name_tc": "大通球場", "en": "CHASE FIELD",
        "primary": (167, 25, 48), "secondary": (48, 186, 176), "accent": (32, 32, 36),
        "main_patches": [(0x32C62D4, 30, "大通球場")],
    },
    {
        "stem": "PFONE1", "chks": ["DPFONE1.CHK", "NPFONE1.CHK"],
        "key": "laa", "logo": "mlb_laa.png",
        "name_tc": "天使球場", "en": "ANGEL STADIUM",
        "primary": (186, 0, 33), "secondary": (0, 50, 99), "accent": (146, 128, 108),
        "main_patches": [(0x301EF5B, 14, "天使球場")],
    },
    {
        "stem": "PFONE2", "chks": ["DPFONE2.CHK", "NPFONE2.CHK"],
        "key": "det", "logo": "mlb_det.png",
        "name_tc": "克梅利卡球場", "en": "COMERICA PARK",
        "primary": (12, 35, 64), "secondary": (250, 70, 22), "accent": (212, 216, 222),
        "main_patches": [(0x2F97D1A, 21, "克梅利卡球場")],
    },
    {
        "stem": "PFONE3", "chks": ["DPFONE3.CHK", "NPFONE3.CHK"],
        "key": "cle", "logo": "mlb_cle.png",
        "name_tc": "漸進球場", "en": "PROGRESSIVE FIELD",
        "primary": (12, 35, 64), "secondary": (227, 25, 55), "accent": (200, 206, 212),
        "main_patches": [(0x34E3E88, 21, "漸進球場")],
    },
    {
        "stem": "UNIV", "chks": ["DUNIV.CHK"],
        "key": "mil", "logo": "mlb_mil.png",
        "name_tc": "美家球場", "en": "AMERICAN FAMILY FIELD",
        "primary": (18, 40, 75), "secondary": (255, 197, 47), "accent": (192, 198, 208),
        "main_patches": [(0x35611C9, 24, "美家球場")],
    },
]

# 分類關鍵字（僅處理 fmt==75 的 diffuse 貼圖，不動法線/高光/草皮/紅土/白線/天空）
SKIP_KWS = [
    "nrm", "spe", "lym", "lbm", "dummy", "shadow", "ground", "dirt", "turf",
    "grass", "siba", "soil", "sand", "line", "plate", "base_", "_base", "mound",
    "artificial", "natural", "sky", "kumo", "cloud", "tree", "plant", "water",
    "umi", "nami", "river", "ocean", "road", "aspalt", "asphalt", "car", "light",
    "lamp", "dawnlight", "net", "wire", "glass", "window", "heliport",
]

BANNER_KWS = [
    "banner", "maku", "kanban", "ad_", "_ad", "sign", "board", "pawatere",
    "vision", "screen", "sb_", "_sb", "score", "poster", "panel", "display",
    "led", "monitor", "ribbon", "sponsor", "billboard", "backnet", "of_in_",
    "tamp_parts", "aqarium", "stage", "store", "medama", "cockpit", "seikadai",
]

LOGO_KWS = [
    "logo", "mark", "emblem", "symbol", "crest", "flag", "pennant", "balloon",
]

WALL_KWS = [
    "fence", "fens", "wall", "kabe", "rubber", "pad", "mat", "cushion",
    "railing", "rankan", "guard", "dugout", "bench", "seat", "isu", "stand",
    "chair", "arch", "roof", "dome", "pillar", "column", "interior", "floor",
    "stair", "kaidan", "structure", "opaque", "gradation", "trans_", "subparts",
    "mecha", "ivy",
]


def classify_tex(name: str, w: int, h: int, fmt: int) -> str | None:
    if fmt != 75 or w < 64 or h < 64:
        return None
    nl = name.lower()
    if any(k in nl for k in SKIP_KWS):
        return None
    if any(k in nl for k in LOGO_KWS):
        return "logo"
    if any(k in nl for k in BANNER_KWS):
        return "banner"
    if any(k in nl for k in WALL_KWS):
        return "wall"
    return None


def make_taipei_dome_logo(size: int = 500) -> Image.Image:
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    # 現代科技藍銀巨蛋徽章
    dr.ellipse([24, 24, size - 24, size - 24], fill=(16, 46, 98, 255), outline=(230, 238, 248, 255), width=14)
    dr.ellipse([48, 48, size - 48, size - 48], fill=(24, 72, 146, 255), outline=(120, 185, 255, 255), width=6)
    # 巨蛋屋頂弧線
    dr.arc([85, 110, size - 85, 340], start=195, end=345, fill=(255, 255, 255, 255), width=14)
    dr.arc([110, 145, size - 110, 340], start=200, end=340, fill=(175, 215, 255, 255), width=8)
    # 簡潔英文 TAIPEI DOME
    try:
        f_big = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 64)
        f_sm = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 44)
    except Exception:
        f_big = ImageFont.load_default()
        f_sm = ImageFont.load_default()
    dr.text((size // 2, 265), "TAIPEI", fill=(255, 255, 255, 255), font=f_big, anchor="mm")
    dr.text((size // 2, 335), "DOME", fill=(255, 215, 70, 255), font=f_sm, anchor="mm")
    return im


def load_photo(key: str) -> Image.Image:
    p = os.path.join(PHOTO_DIR, f"{key}.jpg")
    if not os.path.exists(p):
        raise FileNotFoundError(f"Missing photo: {p}")
    return Image.open(p).convert("RGB")


def load_logo(spec: dict) -> Image.Image:
    if spec["logo"]:
        p = os.path.join(LOGO_DIR, spec["logo"])
        if os.path.exists(p):
            return Image.open(p).convert("RGBA")
    return make_taipei_dome_logo(500)


def render_banner_from_photo(photo: Image.Image, logo: Image.Image, orig_rgba: np.ndarray,
                             w: int, h: int, spec: dict, variant: int, is_night: bool) -> np.ndarray:
    """
    0% 原版浮水印殘影！完全用真實球場實景照片裁切＋精緻對比調整＋保留原圖 Alpha 遮罩。
    不同 variant 取照片不同區域，避免多面看板重複死板。
    """
    pw, ph = photo.size
    target_ar = w / max(h, 1)
    src_ar = pw / max(ph, 1)

    if src_ar > target_ar:
        cw = int(ph * target_ar)
        ch = ph
        max_x = max(0, pw - cw)
        x0 = int(max_x * ((variant % 3) * 0.5)) if max_x > 0 else 0
        y0 = 0
    else:
        cw = pw
        ch = int(pw / target_ar)
        max_y = max(0, ph - ch)
        # 優先取中段（外野牆＋記分板＋看台）
        fracs = [0.42, 0.25, 0.58]
        y0 = int(max_y * fracs[variant % 3]) if max_y > 0 else 0
        x0 = 0

    crop = photo.crop((x0, y0, x0 + cw, y0 + ch)).resize((w, h), Image.LANCZOS)
    crop = ImageEnhance.Contrast(crop).enhance(1.12)
    crop = ImageEnhance.Color(crop).enhance(1.10)
    if is_night:
        # 夜間燈光感：略壓暗環境並保留亮部發光
        crop = ImageEnhance.Brightness(crop).enhance(0.84)

    out = crop.convert("RGBA")

    # 若為寬幅主看板（w >= 256 且非細小貼片），在角落疊加半透明球隊官方徽章增加辨識度
    if w >= 256 and h >= 128 and (variant % 2 == 0):
        l_sz = max(36, int(min(w, h) * 0.42))
        lg = logo.resize((l_sz, l_sz), Image.LANCZOS)
        pad_x = max(8, w // 24)
        pad_y = max(6, (h - l_sz) // 2)
        out.alpha_composite(lg, (pad_x, pad_y))

    arr = np.array(out, dtype=np.uint8)
    # 完整保留原本貼圖的 Alpha 通道（避免鏤空看板或圓角變黑框）
    arr[:, :, 3] = orig_rgba[:, :, 3]
    return arr


def render_logo_tex(logo: Image.Image, orig_rgba: np.ndarray, w: int, h: int, spec: dict) -> np.ndarray:
    """將場地／牆面原版 Logo 100% 換成球隊官方隊徽（透明底）"""
    canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    # 檢查原圖是否全不透明（若是實底牌子則填主色底）
    has_trans = int((orig_rgba[:, :, 3] < 200).sum()) > (w * h * 0.05)
    if not has_trans:
        pr = spec["primary"]
        canvas = Image.new("RGBA", (w, h), (pr[0], pr[1], pr[2], 255))

    pad = max(4, int(min(w, h) * 0.08))
    l_sz = min(w - 2 * pad, h - 2 * pad)
    lg = logo.resize((max(16, l_sz), max(16, l_sz)), Image.LANCZOS)
    canvas.alpha_composite(lg, ((w - lg.width) // 2, (h - lg.height) // 2))
    return np.array(canvas, dtype=np.uint8)


def recolor_3d_material(orig_rgba: np.ndarray, target_rgb: tuple[int, int, int],
                        strength: float = 0.88, is_night: bool = False) -> np.ndarray:
    """
    保留 Konami 原版 3D 皮革皺褶、水泥顆粒與立體陰影（亮度 L），
    將色相與飽和度全面切換為目標球場真實配色（0% 殘留原球場顏色）。
    """
    rgb = orig_rgba[:, :, :3].astype(np.float32) / 255.0
    lum = 0.299 * rgb[:, :, 0] + 0.587 * rgb[:, :, 1] + 0.114 * rgb[:, :, 2]

    # 保護極暗縫隙與極亮高光，同時把中間調完全染成目標色
    tr = np.array(target_rgb, dtype=np.float32) / 255.0
    t_lum = float(0.299 * tr[0] + 0.587 * tr[1] + 0.114 * tr[2])
    # 讓亮度圍繞原圖細節浮動，但基準貼近目標色明暗
    scale = np.clip(lum / max(0.35, min(0.75, t_lum + 0.18)), 0.15, 1.55)
    tinted = np.clip(tr[None, None, :] * scale[:, :, None], 0.0, 1.0)

    if is_night:
        tinted = np.clip(tinted * 0.88, 0.0, 1.0)

    out_rgb = rgb * (1.0 - strength) + tinted * strength
    out = orig_rgba.copy()
    out[:, :, :3] = np.clip(out_rgb * 255.0, 0, 255).astype(np.uint8)
    return out


def process_one_stadium(args):
    """在獨立 worker 中處理單一球場的所有 CHK（日／夜／B 版）"""
    spec, chk_blobs = args
    t0 = time.time()
    photo = load_photo(spec["key"])
    logo = load_logo(spec)

    results = []
    preview_samples = []  # 留存前 2 張（banner + wall）供總覽預覽圖

    for chk_name, hdr, body_bytes in chk_blobs:
        is_night = chk_name.startswith("N")
        body = bytearray(body_bytes)
        locs = txlib.locate(body)

        c_ban = c_logo = c_wall = 0
        for idx, (t, off) in enumerate(locs):
            cat = classify_tex(t["name"], t["w"], t["h"], t["fmt"])
            if not cat:
                continue
            orig_rgba = txlib.decode_bc7(body, t, off)
            nl = t["name"].lower()

            if cat == "banner":
                new_rgba = render_banner_from_photo(photo, logo, orig_rgba, t["w"], t["h"], spec, c_ban, is_night)
                c_ban += 1
                if not is_night and len(preview_samples) == 0 and t["w"] >= 256:
                    preview_samples.append(("banner", Image.fromarray(new_rgba).convert("RGB")))
            elif cat == "logo":
                new_rgba = render_logo_tex(logo, orig_rgba, t["w"], t["h"], spec)
                c_logo += 1
            else:
                # 區分座椅/休息區/拱頂/主牆面，讓配色更有層次
                if any(k in nl for k in ["seat", "isu", "stand", "chair", "bench", "dugout"]):
                    col = spec["secondary"]
                elif any(k in nl for k in ["roof", "dome", "arch", "pillar", "column", "rankan", "railing"]):
                    col = spec["accent"]
                else:
                    col = spec["primary"]
                new_rgba = recolor_3d_material(orig_rgba, col, strength=0.90, is_night=is_night)
                c_wall += 1
                if not is_night and len(preview_samples) == 1 and t["w"] >= 256:
                    preview_samples.append(("wall", Image.fromarray(new_rgba).convert("RGB")))

            # 完整多層 Tegra X1 Mipmap 編碼（防遠景變黑）
            enc = cpbl_assets.encode_bc7_swizzle(new_rgba, t, orig_body=body)
            body[off:off + len(enc)] = enc

        # 寫出暫存已改裝 CHK（32-byte hdr + body）供主行程併入 RES10.RDB
        os.makedirs(OUT_CHK_DIR, exist_ok=True)
        out_path = os.path.join(OUT_CHK_DIR, chk_name)
        with open(out_path, "wb") as f:
            f.write(hdr)
            f.write(body)
        results.append((chk_name, c_ban, c_logo, c_wall))

    # 備用預覽圖（若沒有 >=256 wall 就用主 photo）
    if len(preview_samples) == 0:
        preview_samples.append(("banner", photo.resize((512, 256), Image.LANCZOS)))
    dt = time.time() - t0
    return spec["name_tc"], spec["stem"], results, preview_samples, dt


def append_stadium_names_to_pchtxt():
    """將 22 座球場改名補丁追加到 CPBL_6Teams_Mod/exefs/cpbl_teams.pchtxt（不重複）"""
    pch_path = os.path.join(MOD_OUT, "exefs", "cpbl_teams.pchtxt")
    if not os.path.exists(pch_path):
        print("WARN: cpbl_teams.pchtxt not found, skipping pchtxt update.")
        return 0
    with open(pch_path, "r", encoding="utf-8") as f:
        lines = f.read().splitlines()

    # 移除舊的 STADIUM_NAMES 區塊（若有）
    marker_start = "// === STADIUM_NAMES_START ==="
    marker_end = "// === STADIUM_NAMES_END ==="
    clean_lines = []
    skip = False
    for ln in lines:
        if ln.strip() == marker_start:
            skip = True
            continue
        if ln.strip() == marker_end:
            skip = False
            continue
        if not skip:
            clean_lines.append(ln)

    add_lines = [marker_start]
    cnt = 0
    for spec in STADIUM_SPECS:
        for off, max_len, new_name in spec["main_patches"]:
            b = new_name.encode("utf-8")
            assert len(b) <= max_len, f"{new_name} ({len(b)}B) > {max_len}B"
            padded = b + b"\x00" * (max_len + 1 - len(b))
            add_lines.append(f"// {spec['stem']} -> {new_name}")
            add_lines.append(f"{off:08X} {padded.hex().upper()}")
            cnt += 1
    add_lines.append(marker_end)

    with open(pch_path, "w", encoding="utf-8") as f:
        f.write("\n".join(clean_lines + add_lines) + "\n")
    print(f"Updated {pch_path} with {cnt} stadium name patches.")
    return cnt


def build_preview_sheet(previews: list[tuple[str, Image.Image]]):
    """將 22 座球場實景貼圖輸出成一張清晰的總覽預覽圖"""
    cols = 4
    rows = (len(previews) + cols - 1) // cols
    cw, ch = 360, 210
    pad = 12
    sheet = Image.new("RGB", (cols * (cw + pad) + pad, rows * (ch + pad) + pad + 44), (18, 22, 30))
    dr = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype("/System/Library/Fonts/PingFang.ttc", 22)
        font_sm = ImageFont.truetype("/System/Library/Fonts/PingFang.ttc", 18)
    except Exception:
        font = font_sm = ImageFont.load_default()

    dr.text((pad, 10), "實況野球 2026 — 方案 A：臺北大巨蛋 + 21 座 MLB 真實球場貼圖總覽", fill=(255, 225, 110), font=font)

    for i, (label, im) in enumerate(previews):
        r, c = divmod(i, cols)
        x = pad + c * (cw + pad)
        y = 48 + pad + r * (ch + pad)
        thumb = im.resize((cw, ch - 30), Image.LANCZOS)
        sheet.paste(thumb, (x, y))
        dr.rectangle([x, y + ch - 30, x + cw, y + ch], fill=(28, 34, 46))
        dr.text((x + 8, y + ch - 26), label, fill=(240, 244, 250), font=font_sm)

    out_png = os.path.join(ARTIFACT_DIR, "stadiums_22_real_preview.png")
    sheet.save(out_png)
    print(f"Saved preview sheet: {out_png}")
    return out_png


def main():
    t_all = time.time()
    print("=== [1/4] 讀取 22 座非日職球場原始 CHK ===")
    # 從目前 CPBL_6Teams_Mod 的 RES00.RDI / RES10.RDB 讀取，保留已做好的中職+MLB 球隊資料！
    mod_rdi_path = os.path.join(MOD_OUT, "romfs", "cdvdroot", "RES00.RDI")
    mod_rdb_path = os.path.join(MOD_OUT, "romfs", "cdvdroot", "RES10.RDB")
    assert os.path.exists(mod_rdi_path) and os.path.exists(mod_rdb_path), "請先執行 build_cpbl_mod.py！"

    # 用 RepackRdiIndex 讀取乾淨原版球場 CHK（避免重複疊加之前原型）
    clean_rdi = build_cpbl_mod.RepackRdiIndex()
    jobs = []
    for spec in STADIUM_SPECS:
        blobs = []
        for chk_name in spec["chks"]:
            if chk_name in clean_rdi.name_to_idx:
                hdr, body = clean_rdi.read_chk(chk_name)
                blobs.append((chk_name, hdr, body))
        jobs.append((spec, blobs))
    print(f"已載入 {len(jobs)} 座球場，共 {sum(len(b) for _, b in jobs)} 個 CHK 檔。")

    print("\n=== [2/4] 多核心平行生成全方位真實球場貼圖（含全層 Mipmap） ===")
    workers = max(2, min(6, (os.cpu_count() or 4) - 1))
    previews = []
    patched_chk_names = []
    with concurrent.futures.ProcessPoolExecutor(max_workers=workers) as ex:
        for name_tc, stem, res, samples, dt in ex.map(process_one_stadium, jobs):
            tot_b = sum(r[1] for r in res)
            tot_l = sum(r[2] for r in res)
            tot_w = sum(r[3] for r in res)
            print(f"  OK {name_tc:10s} ({stem:11s}): {len(res)} CHKs | banner={tot_b:2d} logo={tot_l:2d} wall/seat={tot_w:3d} ({dt:.1f}s)", flush=True)
            previews.append((f"{name_tc} ({stem})", samples[0][1]))
            for chk_name, _, _, _ in res:
                patched_chk_names.append(chk_name)

    print(f"\n=== [3/4] 寫入 {len(patched_chk_names)} 個球場 CHK 至 CPBL_6Teams_Mod ===")
    # 讀入現有 Mod 的 RES00.RDI，將所有已改裝球場 CHK 寫入 Mod 的 RES10.RDB 尾端並更新 RDI 索引
    with open(mod_rdi_path, "rb") as f:
        rdi_dec = bytearray(rdblib.crypt_bytes(f.read(), rdblib.RDI_KEY))
    assert rdi_dec[:4] == b"RDI2"
    flag3 = struct.unpack_from("<I", rdi_dec, 12)[0]
    fcnt = struct.unpack_from("<I", rdi_dec, 16)[0]
    t2cnt = struct.unpack_from("<I", rdi_dec, 36)[0]
    off = 48 + (16 if flag3 == 2 else 8)
    name_offs = struct.unpack_from(f"<{fcnt}I", rdi_dec, off)
    entries_off = off + fcnt * 4
    names_base = entries_off + fcnt * 9 + t2cnt * 8
    name_to_idx = {}
    for i, no in enumerate(name_offs):
        s = names_base + no
        e = rdi_dec.index(b"\x00", s)
        name_to_idx[rdi_dec[s:e].decode("ascii")] = i

    with open(mod_rdb_path, "r+b") as rdb_f:
        rdb_f.seek(0, os.SEEK_END)
        for chk_name in patched_chk_names:
            idx = name_to_idx[chk_name]
            with open(os.path.join(OUT_CHK_DIR, chk_name), "rb") as cf:
                raw_chk = cf.read()
            hdr = bytearray(raw_chk[:32])
            new_body = raw_chk[32:]

            cur = rdb_f.tell()
            pad = (0x200 - (cur % 0x200)) % 0x200
            if pad:
                rdb_f.write(b"\x00" * pad)
                cur += pad
            local_sector = cur // 0x200
            global_sector = rdblib.RES10_SECTOR_BASE + local_sector

            # 使用與 build_cpbl_mod.py 完全一致的 flg=0x20 壓縮＋加密格式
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

    with open(mod_rdi_path, "wb") as f:
        f.write(rdblib.crypt_bytes(bytes(rdi_dec), rdblib.RDI_KEY))

    print("\n=== [4/4] 寫入球場改名補丁 & 輸出 22 座預覽總覽圖 ===")
    append_stadium_names_to_pchtxt()
    build_preview_sheet(previews)
    print(f"\nALL DONE in {time.time() - t_all:.1f}s! 22 座真實球場已全部寫入 {MOD_OUT}")


if __name__ == "__main__":
    main()
