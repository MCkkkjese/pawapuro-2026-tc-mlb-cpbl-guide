#!/usr/bin/env python3
"""漢化核心模式介面貼圖（生涯模式、季賽、榮冠九人、全壘打大賽、實況慶典）
直接輸出至 work/patched_chk/<名稱>.CHK.body，build_full_nsp.py 會自動併入 RES10.RDB。
需用 tools/tex_venv 的 python 執行。
"""
import os
import sys
import time

import etcpak
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import imgtext as T
import rdblib
import txlib

OUT_CHK = os.path.join(HERE, "patched_chk")
PREV_DIR = os.path.join(HERE, "mode_tex_tc_preview")
os.makedirs(OUT_CHK, exist_ok=True)
os.makedirs(PREV_DIR, exist_ok=True)


def encode_bc7_swizzle(arr: np.ndarray, t: dict) -> bytes:
    """RGBA numpy -> etcpak BC7 -> Tegra block-linear swizzle (exact blob size)."""
    h, w = arr.shape[:2]
    assert w == t["w"] and h == t["h"]
    raw_rgba = np.ascontiguousarray(arr, dtype=np.uint8).tobytes()
    bc7 = etcpak.compress_bc7(raw_rgba, w, h)
    wb = ((w + 3) // 4) * 16
    hb = (h + 3) // 4
    lin = np.frombuffer(bc7, dtype=np.uint8).reshape(hb, wb)
    return txlib.swizzle(lin, wb, hb, 1 << t["bh"], t["blob"])


def draw_double_stroke(img, text, box, fill, inner_stroke, outer_stroke=None,
                       size_ratio=0.72, align="center", bold=0.6, shear=0.0, clear=True):
    """Clear box to transparent (if clear=True), then render crisp double-stroked Traditional Chinese text inside box."""
    x0, y0, x1, y1 = box
    out = img.copy()
    if clear:
        out[y0:y1, x0:x1] = 0
    bw, bh = x1 - x0, y1 - y0
    cx = (x0 + x1) // 2
    cy = (y0 + y1) // 2
    em = bh * size_ratio
    ss = 4
    f = T.font(em * ss, "semibold")
    s1 = max(2, int(em * 0.11))
    s2 = max(4, int(em * 0.19)) if outer_stroke else s1
    pad_w = s2 * 2 + 12

    d0 = ImageDraw.Draw(Image.new("L", (8, 8)))
    tw = d0.textbbox((0, 0), text, font=f, stroke_width=s2 * ss)[2] / ss
    if tw + pad_w > bw:
        em = em * (bw - pad_w) / max(1.0, tw)
        f = T.font(em * ss, "semibold")
        s1 = max(2, int(em * 0.11))
        s2 = max(4, int(em * 0.19)) if outer_stroke else s1
        tw = d0.textbbox((0, 0), text, font=f, stroke_width=s2 * ss)[2] / ss

    W = int((bw) * ss)
    H = int((bh) * ss)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    bb = d.textbbox((0, 0), text, font=f, stroke_width=s2 * ss)
    text_w = bb[2] - bb[0]
    text_h = bb[3] - bb[1]
    if align == "left":
        tx = int(4 * ss) - bb[0]
    elif align == "right":
        tx = W - int(4 * ss) - bb[2]
    else:
        tx = (W - text_w) // 2 - bb[0]
    ty = (H - text_h) // 2 - bb[1]

    if outer_stroke:
        d.text((tx, ty), text, font=f, fill=outer_stroke + (255,),
               stroke_width=s2 * ss, stroke_fill=outer_stroke + (255,))
    d.text((tx, ty), text, font=f, fill=fill + (255,),
           stroke_width=s1 * ss, stroke_fill=inner_stroke + (255,))
    d.text((tx, ty), text, font=f, fill=fill + (255,),
           stroke_width=int(bold * ss), stroke_fill=fill + (255,))

    if shear:
        lay = lay.transform(lay.size, Image.AFFINE, (1, shear, -shear * H / 2, 0, 1, 0), resample=Image.BICUBIC)
    lay = lay.resize((bw, bh), Image.LANCZOS)
    base = Image.fromarray(out, "RGBA")
    comp = Image.new("RGBA", base.size, (0, 0, 0, 0))
    comp.paste(lay, (x0, y0))
    return np.array(Image.alpha_composite(base, comp))


# --- 1. LIFE_TITLE.CHK (生涯模式) ---
def patch_life_title(name, arr):
    if name == "46864D4EITLE_LIFE_top_title.tsr":
        # Cleanly redraw the dark-navy rounded stadium pill behind "生涯模式" while preserving the bottom MYLIFE pill (y >= 178)
        out = arr.copy()
        out[0:178, :] = 0
        # Draw a sleek rounded dark-navy pill with light-blue rim matching the original badge
        pill = Image.new("RGBA", (out.shape[1], out.shape[0]), (0, 0, 0, 0))
        d = ImageDraw.Draw(pill)
        d.rounded_rectangle((14, 14, 816, 206), radius=96, fill=(10, 42, 84, 255), outline=(120, 185, 235, 255), width=6)
        d.rounded_rectangle((22, 22, 808, 198), radius=88, fill=(10, 42, 84, 255), outline=(35, 95, 165, 255), width=4)
        pill_arr = np.array(pill)
        # Keep original bottom MYLIFE badge (y >= 178) on top of the pill
        out[:178, :] = pill_arr[:178, :]
        # Blend pill under transparent areas of y >= 178
        orig_bot = Image.fromarray(arr[178:, :], "RGBA")
        pill_bot = Image.fromarray(pill_arr[178:, :], "RGBA")
        out[178:, :] = np.array(Image.alpha_composite(pill_bot, orig_bot))
        out = draw_double_stroke(out, "生涯模式", (80, 14, 750, 174),
                                 fill=(255, 200, 40), inner_stroke=(185, 35, 20), outer_stroke=(255, 255, 255),
                                 size_ratio=0.78, bold=1.2, shear=0.06, clear=False)
        return out
    if name in ("2520F910_top_player_type_00.tsr", "D0A3CDF8_top_player_type_01.tsr"):
        is_gray = (name == "D0A3CDF8_top_player_type_01.tsr")
        out = arr.copy()
        rows = [
            ((100, 12, 850, 168), "職棒人生篇", (255, 210, 45), (170, 30, 15)),
            ((100, 194, 850, 352), "憧憬現役選手篇", (255, 210, 45), (170, 30, 15)),
            ((100, 376, 850, 534), "自創選手篇", (255, 210, 45), (170, 30, 15)),
            ((90, 554, 700, 690), "職棒人生篇", (255, 255, 255), (25, 85, 185)),
            ((90, 714, 700, 850), "憧憬現役選手篇", (255, 255, 255), (25, 85, 185)),
            ((90, 874, 700, 1010), "自創選手篇", (255, 255, 255), (25, 85, 185)),
        ]
        for box, tc, fg, st in rows:
            if is_gray:
                fg = (195, 195, 195)
                st = (95, 95, 95)
            out = draw_double_stroke(out, tc, box, fill=fg, inner_stroke=st, outer_stroke=(255, 255, 255),
                                     size_ratio=0.68, bold=0.8)
        return out
    return None


# --- 2. PEN_TITLE.CHK (季賽) ---
def patch_pen_title(name, arr):
    if name == "FB74FBFFEN_TITLE_PEN_top_00.tsr":
        out = arr.copy()
        # Keep PENNANT subtitle at y=169..197, replace katakana ペナント at y=40..165
        out = draw_double_stroke(out, "季賽模式", (120, 36, 595, 164),
                                 fill=(255, 180, 35), inner_stroke=(145, 35, 20), outer_stroke=(255, 255, 255),
                                 size_ratio=0.78, bold=1.0, shear=0.06)
        return out
    if name == "55E622DB_TITLE_PEN_top_menu.tsr":
        out = arr.copy()
        items = [
            ((16, 8, 285, 76), "重新開始"),
            ((16, 90, 285, 158), "繼續遊玩"),
            ((16, 174, 210, 242), "說明"),
        ]
        for box, tc in items:
            out = draw_double_stroke(out, tc, box, fill=(255, 255, 255), inner_stroke=(35, 50, 130),
                                     size_ratio=0.72, align="left", bold=0.8)
        return out
    return None


# --- 3. HSIM_TITLE.CHK (榮冠九人) ---
def patch_hsim_title(name, arr):
    if name == "A5102C01ITLE_SIM_top_icon_L.tsr":
        out = arr.copy()
        # Left side has 3 menu texts at x=0..300, y=218..426; right side (x>=305) has icons — DO NOT touch x>=305!
        items = [
            ((4, 222, 312, 286), "開始遊玩"),
            ((4, 288, 312, 354), "繼續遊玩"),
            ((4, 356, 316, 424), "線上大賽"),
        ]
        for box, tc in items:
            out = draw_double_stroke(out, tc, box, fill=(255, 255, 255), inner_stroke=(20, 65, 130),
                                     size_ratio=0.68, align="center", bold=0.8)
        return out
    if name == "658BA161ITLE_SIM_top_icon_S.tsr":
        out = arr.copy()
        items = [
            ((4, 142, 240, 195), "職棒選手圖鑑"),
            ((4, 196, 240, 248), "日本地圖"),
            ((250, 196, 420, 248), "說明"),
        ]
        for box, tc in items:
            out = draw_double_stroke(out, tc, box, fill=(255, 255, 255), inner_stroke=(20, 65, 130),
                                     size_ratio=0.70, align="center", bold=0.7)
        return out
    if name == "F28232B8ITLE_SIM_top_select.tsr":
        out = arr.copy()
        # Top question line (y=0..58); bottom has white divider line around y=62..72; two mode headers below y=80
        out = draw_double_stroke(out, "要以哪個遊戲模式開始？", (20, 2, 820, 56),
                                 fill=(255, 255, 255), inner_stroke=(20, 35, 60), size_ratio=0.74, bold=0.7)
        out = draw_double_stroke(out, "邁向名門棒球隊！", (0, 80, 456, 144),
                                 fill=(220, 255, 160), inner_stroke=(25, 85, 55), size_ratio=0.68, bold=0.7)
        out = draw_double_stroke(out, "(一般模式)", (60, 144, 385, 204),
                                 fill=(220, 255, 160), inner_stroke=(25, 85, 55), size_ratio=0.68, bold=0.7)
        out = draw_double_stroke(out, "邁向甲子園！", (456, 80, 860, 144),
                                 fill=(255, 180, 220), inner_stroke=(130, 30, 85), size_ratio=0.68, bold=0.7)
        out = draw_double_stroke(out, "(3年模式)", (500, 144, 815, 204),
                                 fill=(255, 180, 220), inner_stroke=(130, 30, 85), size_ratio=0.68, bold=0.7)
        return out
    return None


# --- 4. D2D_HATK_OPENING.CHK (全壘打大賽開場規則) ---
def patch_hatk_opening(name, arr):
    if name == "6F9216AEG_GAME_hr_demo_rule.tsr":
        out = arr.copy()
        out = draw_double_stroke(out, "對戰規則", (2, 2, 380, 82),
                                 fill=(255, 255, 255), inner_stroke=(15, 75, 225), size_ratio=0.74, align="left", bold=0.9, shear=0.08)
        out = draw_double_stroke(out, "驟死賽規則", (2, 86, 470, 168),
                                 fill=(255, 255, 255), inner_stroke=(15, 75, 225), size_ratio=0.74, align="left", bold=0.9, shear=0.08)
        out = draw_double_stroke(out, "輪", (2, 174, 92, 252),
                                 fill=(255, 255, 255), inner_stroke=(15, 75, 225), size_ratio=0.76, align="left", bold=0.9, shear=0.08)
        return out
    return None


# --- 5. G2D_HATK_SA.CHK (全壘打積分挑戰 HUD) ---
def patch_hatk_sa(name, arr):
    if name == "7348BFBD_HATK_SA_GAME_hr_sa.tsr":
        out = arr.copy()
        # Left vertical blue border bar is at x=0..25! Keep x=0..25 intact!
        # Row 1: いまの打者の記録 (x=30..365, y=4..54)
        out = draw_double_stroke(out, "目前打者紀錄", (30, 4, 365, 56),
                                 fill=(120, 255, 140), inner_stroke=(15, 65, 195), size_ratio=0.72, align="center", bold=0.6)
        # Row 2: これまでの最高記録 (x=28..380, y=58..112)
        out = draw_double_stroke(out, "歷來最高紀錄", (28, 58, 380, 112),
                                 fill=(255, 185, 235), inner_stroke=(15, 65, 195), size_ratio=0.72, align="center", bold=0.6)
        # Row 3: ホームラン (x=28..224, y=114..168) — keep 本/点 & yellow bar at x>=226 intact!
        out = draw_double_stroke(out, "全壘打", (28, 114, 222, 168),
                                 fill=(255, 225, 80), inner_stroke=(15, 65, 195), size_ratio=0.72, align="center", bold=0.6)
        # Row 5: ヒット (x=28..148, y=224..278) & おまけ (x=152..320, y=224..284)
        out = draw_double_stroke(out, "安打", (28, 224, 146, 278),
                                 fill=(255, 225, 80), inner_stroke=(15, 65, 195), size_ratio=0.72, align="center", bold=0.6)
        out = draw_double_stroke(out, "加分", (152, 224, 326, 294),
                                 fill=(255, 185, 235), inner_stroke=(15, 65, 195), size_ratio=0.72, align="center", bold=0.6)
        # Row 6: スコア (x=28..155, y=284..336)
        out = draw_double_stroke(out, "分數", (28, 284, 155, 336),
                                 fill=(255, 225, 80), inner_stroke=(15, 65, 195), size_ratio=0.72, align="center", bold=0.6)
        # Row 7: のこり (x=28..150, y=340..390)
        out = draw_double_stroke(out, "剩餘", (28, 340, 150, 390),
                                 fill=(255, 225, 80), inner_stroke=(15, 65, 195), size_ratio=0.72, align="center", bold=0.6)
        return out
    return None


# --- 6. G2D_HATK_LONG_COMMON.CHK (全壘打大賽通關/分數) ---
def patch_hatk_long(name, arr):
    if name == "27712131_GAME_hr_hb_call_00.tsr":
        return draw_double_stroke(arr, "過關！", (4, 4, 384, 156),
                                  fill=(255, 220, 60), inner_stroke=(125, 55, 10), outer_stroke=(255, 255, 255),
                                  size_ratio=0.78, align="center", bold=1.2, shear=0.08)
    if name == "48CC6040r_score_long_num_00.tsr":
        # Replace スコア at x=2..236, y=200..286, keep 点 at x>=240
        return draw_double_stroke(arr, "分數", (2, 200, 236, 286),
                                  fill=(255, 225, 40), inner_stroke=(155, 25, 15), size_ratio=0.74, align="center", bold=0.8, shear=0.08)
    if name == "E5847B89r_score_long_num_02.tsr":
        return draw_double_stroke(arr, "分數", (2, 200, 236, 286),
                                  fill=(230, 220, 255), inner_stroke=(45, 25, 105), size_ratio=0.74, align="center", bold=0.8, shear=0.08)
    return None


# --- 7. FES_MAIN_MENU.CHK (實況慶典主選單與橫幅) ---
FES_TITLES = {
    "489C1D3DNU_FES_main_title01.tsr": "不可大意的第2輪！",
    "527D742ANU_FES_main_title02.tsr": "強敵雲集的第3輪！",
    "C4E49C99NU_FES_main_title03.tsr": "一敗塗地的準決賽！",
    "F0D5842ANU_FES_main_title04.tsr": "爭奪王者寶座的最終決戰！",
    "DA20F34BNU_FES_main_title05.tsr": "最強BOSS現身！",
    "9793EF05NU_FES_main_title06.tsr": "第1輪、對手球隊是誰!!",
    "C0632897NU_FES_main_title07.tsr": "第2輪、對手球隊是誰!!",
    "8D41B28ENU_FES_main_title08.tsr": "第3輪、對手球隊是誰!!",
    "9ACBBAD4NU_FES_main_title09.tsr": "準決賽、對手球隊是誰!!",
    "9F6589E8NU_FES_main_title10.tsr": "決賽、勝利女神會向誰微笑!!",
    "090969C1NU_FES_main_title11.tsr": "命運的最終戰、對手竟然是!!",
}


def patch_fes_menu(name, arr):
    if name in FES_TITLES:
        return draw_double_stroke(arr, FES_TITLES[name], (8, 8, 960, 120),
                                  fill=(255, 255, 255), inner_stroke=(25, 25, 35), outer_stroke=(255, 255, 255),
                                  size_ratio=0.66, align="left", bold=0.8)
    if name == "20087CE4ES_main_icon_s_text.tsr":
        out = arr.copy()
        labels = ["比賽", "我的球隊", "挖角", "能力提升", "道具", "商店"]
        # 6 evenly spaced rows across height 512 (wait: let's measure vertical bands dynamically!)
        has = (arr[..., 3] > 20).any(axis=1)
        bands = []
        in_b = False; y0 = 0
        for y, v in enumerate(has):
            if v and not in_b: y0 = y; in_b = True
            elif not v and in_b:
                if y - y0 >= 15: bands.append((y0, y))
                in_b = False
        if in_b and arr.shape[0] - y0 >= 15: bands.append((y0, arr.shape[0]))
        if len(bands) == len(labels):
            for (y0, y1), tc in zip(bands, labels):
                out = draw_double_stroke(out, tc, (2, max(0, y0 - 4), 254, min(512, y1 + 4)),
                                         fill=(255, 255, 255), inner_stroke=(20, 20, 30), size_ratio=0.72, bold=0.7)
            return out
    return None


# --- 8. CMP_TOP.CHK (大賽主選單) ---
def patch_cmp_top(name, arr):
    if name == "18F6CE5ETOP_CMP_top_menu_tx.tsr":
        out = arr.copy()
        # Left column (orange): x=12..368; Right column (blue): x=376..730
        rows = [
            (32, 156, "聯賽"),
            (214, 336, "錦標賽"),
            (560, 678, "重新開始"),
            (736, 850, "繼續遊玩"),
            (870, 952, "說明"),
        ]
        for y0, y1, tc in rows:
            if tc == "說明":
                out = draw_double_stroke(out, tc, (30, y0, 210, y1), fill=(255, 255, 255), inner_stroke=(195, 90, 15), size_ratio=0.72, bold=0.7)
                out = draw_double_stroke(out, tc, (240, y0, 430, y1), fill=(255, 255, 255), inner_stroke=(25, 75, 210), size_ratio=0.72, bold=0.7)
            else:
                out = draw_double_stroke(out, tc, (12, y0, 368, y1), fill=(255, 255, 255), inner_stroke=(195, 90, 15), size_ratio=0.72, bold=0.8)
                out = draw_double_stroke(out, tc, (376, y0, 730, y1), fill=(255, 255, 255), inner_stroke=(25, 75, 210), size_ratio=0.72, bold=0.8)
        return out
    return None


# --- 9. D2D_HATK_*_RESULT.CHK (全壘打模式結算) ---
def patch_hatk_result(name, arr):
    if name == "E18AB37Ehr_result_record_00.tsr":
        # Keep the bottom blue bar (y >= 88), replace 今回の記録 above it
        out = arr.copy()
        out[:86, :660] = 0
        out = draw_double_stroke(out, "本次紀錄", (60, 4, 600, 108),
                                 fill=(255, 215, 45), inner_stroke=(155, 55, 10), outer_stroke=(255, 255, 255),
                                 size_ratio=0.76, bold=1.0, clear=False)
        return out
    if name == "7203218Dhr_result_record_01.tsr":
        out = arr.copy()
        items = [
            ((2, 2, 300, 54), "積分挑戰"),
            ((2, 58, 336, 114), "全壘打對決 /"),
            ((2, 116, 310, 170), "驟死賽規則"),
            ((2, 174, 240, 228), "對戰規則"),
        ]
        for box, tc in items:
            out = draw_double_stroke(out, tc, box, fill=(255, 255, 255), inner_stroke=(15, 65, 195),
                                     size_ratio=0.74, align="left", bold=0.8, shear=0.06)
        return out
    if name == "E8BDEC17sa_result_highscore.tsr":
        return draw_double_stroke(arr, "刷新最高分！", (2, 2, 595, 106),
                                  fill=(255, 210, 50), inner_stroke=(135, 35, 15), outer_stroke=(255, 255, 255),
                                  size_ratio=0.76, align="left", bold=1.0, shear=0.08)
    if name in ("48CC6040r_score_long_num_00.tsr", "E5847B89r_score_long_num_02.tsr"):
        return patch_hatk_long(name, arr)
    return None


# --- 10. G2D_HATK_ITEM_LIST.CHK (全壘打模式道具列表) ---
def patch_hatk_item_list(name, arr):
    if name == "7B8AF5A4AME_hr_hb_list_item.tsr":
        return draw_double_stroke(arr, "道具一覽", (2, 2, 320, 72),
                                  fill=(110, 225, 255), inner_stroke=(15, 95, 225), outer_stroke=(255, 255, 255),
                                  size_ratio=0.76, align="left", bold=0.9, shear=0.06)
    return None


# --- 11. G2D_CAMP.CHK (練習模式 HUD) ---
def patch_g2d_camp(name, arr):
    if name == "A6BF3486AMP_GAME_training01.tsr":
        out = arr.copy()
        # Left vertical blue bar is at x=0..58; text column is x=64..248
        items = [
            ((64, 4, 248, 52), "過關標準", (140, 235, 255)),
            ((64, 54, 248, 102), "最高分數", (255, 195, 240)),
            ((64, 104, 248, 152), "分數", (255, 230, 90)),
            ((64, 154, 248, 202), "剩餘", (255, 230, 90)),
            ((64, 204, 248, 252), "還剩", (255, 230, 90)),
            ((64, 254, 248, 302), "加分", (255, 195, 240)),
        ]
        for box, tc, fg in items:
            out = draw_double_stroke(out, tc, box, fill=fg, inner_stroke=(15, 65, 195), size_ratio=0.72, align="right", bold=0.6)
        return out
    if name == "0FAC6525AMP_GAME_training02.tsr":
        out = arr.copy()
        # Keep top blue banner (y<86) and left red "投球" (x<118, y=90..146)
        out = draw_double_stroke(out, "自動配球", (122, 90, 326, 146), fill=(255, 255, 255), inner_stroke=(15, 65, 210), size_ratio=0.74, bold=0.8)
        out = draw_double_stroke(out, "依序投球", (122, 146, 326, 200), fill=(255, 255, 255), inner_stroke=(15, 65, 210), size_ratio=0.74, bold=0.8)
        out = draw_double_stroke(out, "指定進壘點", (110, 200, 344, 254), fill=(255, 255, 255), inner_stroke=(15, 65, 210), size_ratio=0.72, bold=0.8)
        return out
    if name == "1A6A2F7AAMP_GAME_training05.tsr":
        out = arr.copy()
        # Keep "打球" on left (x<156), replace "おまかせ" on right (x=156..332, y=80..128)
        out = draw_double_stroke(out, "自動", (158, 80, 330, 128), fill=(255, 255, 255), inner_stroke=(15, 65, 210), size_ratio=0.76, bold=0.8)
        return out
    return None


# --- 12. G2D_CHAMP.CHK (大賽 HUD) ---
def patch_g2d_champ(name, arr):
    if name == "2B155F5FMP_GAME_time_inning.tsr":
        out = arr.copy()
        # Replace "規定イニング" at x=0..180, y=0..38; keep "回" at x>=190
        out = draw_double_stroke(out, "規定局數", (2, 0, 182, 38), fill=(255, 255, 255), inner_stroke=(15, 65, 130), size_ratio=0.74, align="left", bold=0.7)
        return out
    return None


# --- 13. COL_TOP.CHK (實況野球收藏館) ---
def patch_col_top(name, arr):
    if name == "E770DFD9COL_TOP_COL_top.tsr":
        out = arr.copy()
        # Keep PP coin at x>=730 and year 1994-2024 at y=95..140; replace katakana title at x=4..725, y=4..94
        out = draw_double_stroke(out, "實況野球收藏館", (8, 4, 720, 94),
                                 fill=(255, 195, 45), inner_stroke=(115, 45, 5), size_ratio=0.78, align="center", bold=1.0)
        return out
    return None


# --- 14. ATL_TOP.CHK (我的球員聯盟) ---
def patch_atl_top(name, arr):
    if name == "74206052_TOP_ATL_md_ability.tsr":
        out = arr.copy()
        out = draw_double_stroke(out, "球隊能力變動", (4, 4, 370, 62),
                                 fill=(25, 75, 140), inner_stroke=(25, 75, 140), size_ratio=0.76, align="left", bold=0.8)
        return out
    if name == "508CB283ATL_md_result_title.tsr":
        return draw_double_stroke(arr, "本季戰績", (4, 2, 340, 60),
                                  fill=(25, 75, 140), inner_stroke=(25, 75, 140), size_ratio=0.76, align="left", bold=0.8)
    if name == "8A52EAB7ATL_top_ranking_b0.tsr":
        return draw_double_stroke(arr, "你的排名", (4, 2, 240, 60),
                                  fill=(255, 255, 255), inner_stroke=(35, 35, 45), size_ratio=0.74, align="left", bold=0.7)
    return None


JOBS = [
    ("LIFE_TITLE.CHK", patch_life_title),
    ("PEN_TITLE.CHK", patch_pen_title),
    ("HSIM_TITLE.CHK", patch_hsim_title),
    ("D2D_HATK_OPENING.CHK", patch_hatk_opening),
    ("G2D_HATK_SA.CHK", patch_hatk_sa),
    ("G2D_HATK_LONG_COMMON.CHK", patch_hatk_long),
    ("FES_MAIN_MENU.CHK", patch_fes_menu),
    ("CMP_TOP.CHK", patch_cmp_top),
    ("D2D_HATK_SCOATK_RESULT.CHK", patch_hatk_result),
    ("D2D_HATK_HB_BTL_RESULT.CHK", patch_hatk_result),
    ("D2D_HATK_HB_SD_RESULT.CHK", patch_hatk_result),
    ("G2D_HATK_ITEM_LIST.CHK", patch_hatk_item_list),
    ("G2D_CAMP.CHK", patch_g2d_camp),
    ("G2D_CHAMP.CHK", patch_g2d_champ),
    ("COL_TOP.CHK", patch_col_top),
    ("ATL_TOP.CHK", patch_atl_top),
]


def main():
    rdi = rdblib.RdiIndex()
    for fn, fn_patch in JOBS:
        t0 = time.time()
        _, body = rdi.read_chk(fn)
        buf = bytearray(body)
        changed = 0
        tiles = []
        for t, off in txlib.locate(body):
            if t["fmt"] != 75:
                continue
            arr = txlib.decode_bc7(body, t, off)
            new_arr = fn_patch(t["name"], arr)
            if new_arr is not None:
                blob = encode_bc7_swizzle(new_arr, t)
                assert len(blob) == t["blob"]
                buf[off : off + t["blob"]] = blob
                changed += 1
                im = Image.fromarray(new_arr, "RGBA")
                im.thumbnail((512, 256))
                tiles.append((t["name"], im))
        assert len(buf) == len(body)
        out_p = os.path.join(OUT_CHK, fn + ".body")
        with open(out_p, "wb") as f:
            f.write(buf)
        # Save verification preview sheet
        if tiles:
            cols = 2
            rows = (len(tiles) + cols - 1) // cols
            sheet = Image.new("RGBA", (cols * 520, rows * 280), (40, 40, 40, 255))
            d = ImageDraw.Draw(sheet)
            for idx, (lbl, im) in enumerate(tiles):
                r, c = divmod(idx, cols)
                x, y = c * 520 + 4, r * 280 + 20
                sheet.alpha_composite(im, (x, y))
                d.text((x, y - 16), lbl, fill=(0, 255, 128, 255))
            sheet.save(os.path.join(PREV_DIR, fn.replace(".CHK", "_tc.png")))
        print(f"Patched {fn:28s}: {changed:2d} textures -> {out_p} ({time.time()-t0:.1f}s)", flush=True)


if __name__ == "__main__":
    main()
