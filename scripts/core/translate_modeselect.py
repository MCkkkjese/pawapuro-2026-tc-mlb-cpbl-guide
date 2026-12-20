#!/usr/bin/env python3
"""MODESELECT.CHK（主畫面「選擇遊玩模式」）貼圖內日文 → 繁體中文
流程：解 BC7(Tegra block-linear) → 改圖 → etcpak BC7 重壓 → 重新 swizzle → 寫回同大小 blob。
CHK 長度不變，只改 blob 位元組。
用法：  python translate_modeselect.py [--preview]   (--preview 只輸出 PNG，不寫 CHK)
需用 tools/tex_venv 的 python（numpy / Pillow / opencv / etcpak / texture2ddecoder）。
"""
import os
import re
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import imgtext as T
import rdblib
import txlib

PREVIEW_DIR = os.path.join(HERE, "modeselect_tc_png")

# 16 個大按鈕（bt_b_XX / bt_prev_img_b_XX 共用代號）
MODE_TC = {
    "01": "對戰", "02": "大賽", "03": "全壘打大賽", "04": "練習",
    "11": "成功模式", "12": "榮冠九人", "13": "實況慶典", "14": "球隊編成",
    "21": "季賽", "22": "生涯模式", "23": "對決！\n傳奇對戰", "24": "LIVE劇本",
    "31": "錦標賽", "32": "我的球員聯盟", "33": "LIVE球員", "34": "LIVE球隊",
}
# bt_prev_img_b_* 的標題用單行，「對決！傳奇對戰」原圖為兩行
MODE_TC_PREV = dict(MODE_TC)

SMALL_TC = {"01": "實況商店", "02": "選手資料", "03": "新球種開發", "04": "實況辭典", "05": "音效", "06": "設定"}
SMALL_BTN_TC = {"01": "商店", "02": "選手資料", "03": "新球種開發", "04": "實況辭典", "05": "音效", "06": "設定"}


def tex_code(name):
    m = re.search(r"bt_(?:b|s|prev_img_b|prev_img_s)_(\d+)(_dark)?\.tsr$", name, re.I)
    return (m.group(1), bool(m.group(2))) if m else (None, False)


# ---------------------------------------------------------------- bt_b_XX：圖示下方半透明標籤
def do_bt_b(img, code):
    tc = MODE_TC[code].replace("\n", "")
    CX, Y0, Y1 = 136, 212, 242
    reg = img.copy()
    reg[203:256, 0:300] = 0                                    # 清掉原本的標籤底板與字
    f = T.font(26 * 4)
    from PIL import ImageDraw
    d = ImageDraw.Draw(Image.new("L", (4, 4)))
    tw = d.textbbox((0, 0), tc, font=f, stroke_width=1)[2] / 4
    w = int(min(tw + 14, 290))
    reg = T.make_pill(reg, CX, Y0, Y1, w, (0, 58, 100), alpha=92)
    reg, _ = T.draw_text(reg, tc, (CX, (Y0 + Y1) // 2 - 1), 25, (255, 255, 255), max_w=w - 10, bold=0.35)
    return reg


# ---------------------------------------------------------------- bt_prev_img_*：左下角大標題（純白字、無描邊）
def do_prev_label(img, code, two_line_ok=True, table=MODE_TC_PREV):
    reg = img[780:1024]
    white = (T.lum(reg[..., :3]) > 200) & (reg[..., 3] > 200)
    bb = T.bbox_of(white)
    if bb is None:
        return img
    x0, y0, x1, y1 = bb[0], bb[1] + 780, bb[2], bb[3] + 780
    out = img.copy()
    # 該區域只有標題字：連同半透明邊緣一起清掉
    out[780:1024, :700][(out[780:1024, :700, 3] > 0)] = 0
    tc = table[code]
    h = y1 - y0
    lines = tc.count("\n") + 1
    orig_lines = 2 if h > 130 else 1
    if lines != orig_lines and lines == 2 and orig_lines == 1:
        tc = tc.replace("\n", "")
    elif lines == 1 and orig_lines == 2:
        tc = tc.replace("\n", "")
    nl = tc.count("\n") + 1
    em = h / (nl * 1.1) if nl > 1 else min(h * 1.12, 96)
    out, _ = T.draw_text(out, tc, (x0 - 2, y0 - int(em * 0.08)), em, (255, 255, 255), align="left", bold=1.6,
                         max_w=max(200, 760 - x0), line_gap=1.05)
    return out



# ---------------------------------------------------------------- header_live：離線 / 線上 / 連線 / 斷線（透明底，直接抹掉重畫）
def do_header_live(img):
    out = img.copy()
    items = [((4, 2, 170, 40), "離線"), ((174, 2, 340, 40), "線上"), ((354, 2, 420, 40), "連線"), ((434, 2, 500, 40), "斷線")]
    for box, tc in items:
        x0, y0, x1, y1 = box
        reg = out[y0:y1, x0:x1]
        bb = T.bbox_of(reg[..., 3] > 40)
        if bb is None:
            continue
        col = T.text_color(out, (x0 + bb[0], y0 + bb[1], x0 + bb[2], y0 + bb[3]), dark=False, q=3)
        h = bb[3] - bb[1]
        cx, cy = x0 + (bb[0] + bb[2]) // 2, y0 + (bb[1] + bb[3]) // 2
        reg[...] = 0
        out, _ = T.draw_text(out, tc, (cx, cy), h * 1.0, col, bold=1.2, max_w=bb[2] - bb[0] + 20)
    return out


# ---------------------------------------------------------------- header_com：右上角按鈕（深色字抹掉重畫）
HEADER_COM = [
    ((58, 28, 214, 64), "禮物"), ((58, 100, 214, 136), "禮物"), ((58, 172, 214, 208), "禮物"),
    ((330, 28, 428, 64), "說明"), ((330, 100, 454, 136), "公告"), ((330, 172, 454, 208), "公告"),
    ((68, 244, 214, 282), "問卷"), ((56, 356, 366, 394), "法律與隱私權"),
]


def do_header_com(img):
    out = img
    for box, tc in HEADER_COM:
        x0, y0, x1, y1 = box
        out, bb = T.erase_by(out, box, lambda r: (T.lum(r[..., :3]) < 150) & (r[..., 3] > 200), grow=2)
        if bb is None:
            continue
        col = T.text_color(img, bb, dark=True)
        cx, cy = (bb[0] + bb[2]) // 2, (bb[1] + bb[3]) // 2
        out, _ = T.draw_text(out, tc, (cx, cy), (bb[3] - bb[1]) * (0.86 if len(tc) > 4 else 1.0), col, bold=0.35, max_w=bb[2] - bb[0] + 4)
    return out


# ---------------------------------------------------------------- back_bt_bd：タイトルに戻る
def do_back(img):
    out = img.copy()
    box = (0, 88, 256, 128)
    reg = out[box[1]:box[3]]
    bb = T.bbox_of((T.lum(reg[..., :3]) > 200) & (reg[..., 3] > 200))
    if bb is None:
        return img
    reg[...] = 0
    x0, y0, x1, y1 = bb[0], bb[1] + 88, bb[2], bb[3] + 88
    out, _ = T.draw_text(out, "返回標題", (x0 - 2, y0 - 4), (y1 - y0) * 1.0, (255, 255, 255), align="left", bold=0.6, max_w=x1 - x0 + 10)
    return out


# ---------------------------------------------------------------- bt_matching：對戰中
def do_matching(img):
    out, bb = T.erase_by(img, (0, 0, 256, 64), lambda r: (T.lum(r[..., :3]) < 135) & (r[..., 3] > 200), grow=2)
    if bb is None:
        return img
    col = T.text_color(img, bb, dark=True)
    out, _ = T.draw_text(out, "對戰中", ((bb[0] + bb[2]) // 2, (bb[1] + bb[3]) // 2), (bb[3] - bb[1]) * 1.05, col, bold=0.3, max_w=bb[2] - bb[0] + 14)
    return out


# ---------------------------------------------------------------- bt_s_XX：右側選單圖示下方的綠色標籤
def do_bt_s(img, code):
    tc = SMALL_BTN_TC[code]
    reg = img[105:200]
    al = reg[..., 3] > 40
    bb = T.bbox_of(al)
    if bb is None:
        return img
    x0, y0, x1, y1 = bb[0], bb[1] + 105, bb[2], bb[3] + 105
    sub = img[y0:y1, x0:x1]
    m = (T.lum(sub[..., :3]) < 200) & (sub[..., 3] > 200)
    col = tuple(int(v) for v in np.median(sub[m][:, :3], axis=0)) if m.any() else (70, 165, 165)
    wm = (T.lum(sub[..., :3]) > 225) & (sub[..., 3] > 200)
    tb = T.bbox_of(wm)
    th = (tb[3] - tb[1]) if tb else (y1 - y0 - 8)
    out = img.copy()
    out[y0 - 2:y1 + 2, max(0, x0 - 2):x1 + 2] = 0
    from PIL import ImageDraw
    f = T.font(th * 0.82 * 4)
    d = ImageDraw.Draw(Image.new("L", (4, 4)))
    tw = d.textbbox((0, 0), tc, font=f)[2] / 4
    w = int(min(tw + 16, 250))
    cx = (x0 + x1) // 2
    a = int(np.median(sub[m][:, 3])) if m.any() else 255
    out = T.make_pill(out, cx, y0, y1, w, col, alpha=a)
    out, _ = T.draw_text(out, tc, (cx, (y0 + y1) // 2 - 1), th * 0.82, (255, 255, 255), max_w=w - 8, bold=0.4)
    return out



# ---------------------------------------------------------------- bt_info_txt_XX：提示框（標題條 + 內文）
TIP_BARS = {1: (294, 359), 2: (365, 425), 3: (365, 425), 4: (451, 511), 5: (451, 511), 6: (320, 385)}
TIP_TITLE = {1: "我的球員聯盟的玩法", 2: "配對期間", 3: "維護中", 4: "獎勵發放中", 5: "比賽結果公開中", 6: "統計中"}
CYAN = (143, 255, 247)


def _shadow_text(img, text, anchor, size, align="left", fill=(255, 255, 255), max_w=None):
    """白字 + 深色柔影（與原圖內文風格一致）"""
    img, _ = T.draw_text(img, text, (anchor[0] + 1, anchor[1] + 2), size, (8, 35, 55), align=align, max_w=max_w, bold=0.5)
    return T.draw_text(img, text, anchor, size, fill, align=align, max_w=max_w, bold=0.5)



def clean_rows(img, y0, y1, x0, x1, thr=16, grow=3, strip=None):
    """面板內文專用：上下各取一條「沒有字」的邊界帶，求其 RGBA 中位數，再沿垂直方向線性內插當底色；
    與底色差異大者(字 + 柔影)直接塗回底色。面板本身半透明，所以 alpha 也算進差異。"""
    out = img.copy()
    import cv2
    def band(ya, yb):
        r = out[ya:yb, x0:x1].reshape(-1, 4).astype(int)
        r = r[r[:, 3] > 20]
        return np.median(r, axis=0) if len(r) > 50 else None
    top = band(y0 - 8, y0 - 1)
    bot = band(y1 + 1, y1 + 8)
    if top is None:
        top = bot
    if bot is None:
        bot = top
    reg = out[y0:y1, x0:x1]
    n = reg.shape[0]
    t = (np.arange(n) / max(1, n - 1))[:, None]
    bgrow = (top[None, :] * (1 - t) + bot[None, :] * t)            # (n,4)
    if strip:                                                     # 改用「該列左側無字小條」的逐列中位數
        sr = out[y0:y1, strip[0]:strip[1]].astype(int)
        bgrow = np.median(sr, axis=1)
    bg = np.repeat(bgrow[:, None, :], reg.shape[1], axis=1)
    d = np.abs(reg.astype(int) - bg).sum(axis=2)
    m = (d > thr) & (reg[..., 3] > 20)
    m = cv2.dilate(m.astype(np.uint8), np.ones((grow * 2 + 1, grow * 2 + 1), np.uint8)) > 0
    m &= reg[..., 3] > 20
    reg[m] = bg[m].astype(np.uint8)
    return out


def do_tip(img, n):
    L = T.lum(img[..., :3]); A = img[..., 3]
    b0, b1 = TIP_BARS[n]
    out = img
    # 標題：抹掉深色字 → 置中重畫
    out, tb = T.erase_by(out, (0, b0, 512, b1 + 1), lambda r: (T.lum(r[..., :3]) < 110) & (r[..., 3] > 200), grow=2)
    if tb:
        col = T.text_color(img, tb, dark=True)
        out, _ = T.draw_text(out, TIP_TITLE[n], (256, (tb[1] + tb[3]) // 2), (tb[3] - tb[1]) * 1.05, col, bold=0.5, max_w=440)
    def white_mask(r, x_lo=0, x_hi=512):
        m = (T.lum(r[..., :3]) > 215) & (r[..., 3] > 200)
        m[:, :x_lo] = False; m[:, x_hi:] = False
        return m
    if n == 1:
        out = clean_rows(out, 392, 486, 20, 492)
        lines = ["將在成功模式等培育出的原創球員", "上傳至LIVE球員後，", "即可參加我的球員聯盟。"]
        for k, ln in enumerate(lines):
            out, _ = _shadow_text(out, ln, (43, 397 + k * 30), 22, max_w=430)
    elif n == 2:
        out = clean_rows(out, 448, 488, 236, 492)
        out, _ = _shadow_text(out, "無法進行遊戲。", (246, 453), 25, max_w=240)
    elif n == 3:
        out = clean_rows(out, 446, 492, 20, 148)
        out, _ = _shadow_text(out, "請至", (139, 454), 24, align="right")
        out = clean_rows(out, 446, 492, 278, 492)
        out, _ = _shadow_text(out, "了解詳情。", (283, 454), 24, max_w=190)
        # 內嵌小圖示裡的「お知らせ」→「公告」
        out, pb = T.erase_by(out, (152, 452, 252, 488), lambda r: (T.lum(r[..., :3]) < 140) & (r[..., 3] > 200), grow=2)
        if pb:
            col = T.text_color(img, pb, dark=True)
            out, _ = T.draw_text(out, "公告", ((pb[0] + pb[2]) // 2, (pb[1] + pb[3]) // 2), min(24, (pb[3] - pb[1]) * 0.85), col, bold=0.4)
    elif n == 6:
        out, bb = T.erase_by(out, (60, 420, 430, 456), lambda r: (T.lum(r[..., :3]) > 180) & (r[..., 3] > 200), grow=3, radius=4)
        if bb:
            out, _ = T.draw_text(out, "週一 AM2:00〜週二 AM3:00", ((bb[0] + bb[2]) // 2, (bb[1] + bb[3]) // 2), (bb[3] - bb[1]) * 1.0, CYAN, bold=0.6, max_w=340)
        out = clean_rows(out, 418, 456, 428, 492)
        out = clean_rows(out, 456, 486, 60, 460, strip=(24, 46))
        out, _ = _shadow_text(out, "期間無法進行遊戲。", (256, 472), 21, align="center", max_w=360)
    return out


def process(body, preview=False):
    buf = bytearray(body)
    L = txlib.locate(bytes(body))
    import etcpak
    done = []
    if preview:
        os.makedirs(PREVIEW_DIR, exist_ok=True)
    for i, (t, off) in enumerate(L):
        code, dark = tex_code(t["name"])
        n = t["name"]
        if code is None and not re.search(r"(header_live|header_com|back_bt_bd|bt_matching|bt_info_txt_\d+)\.tsr$", n):
            continue
        img = txlib.decode_bc7(body, t, off)
        new = None
        if n.endswith("header_live.tsr"):
            new = do_header_live(img)
        elif n.endswith("header_com.tsr"):
            new = do_header_com(img)
        elif n.endswith("back_bt_bd.tsr"):
            new = do_back(img)
        elif n.endswith("bt_matching.tsr"):
            new = do_matching(img)
        elif re.search(r"bt_info_txt_(\d+)\.tsr$", n):
            new = do_tip(img, int(re.search(r"bt_info_txt_(\d+)\.tsr$", n).group(1)))
        elif re.search(r"_bt_s_\d+\.tsr$", n) and code in SMALL_BTN_TC:
            new = do_bt_s(img, code)
        elif re.search(r"bt_prev_img_s_\d+\.tsr$", n, re.I) and code in SMALL_TC:
            new = do_prev_label(img, code, table=SMALL_TC)
        if new is not None:
            pass
        elif re.search(r"_bt_b_\d+(_dark)?\.tsr$", n) and code in MODE_TC:
            new = do_bt_b(img, code)
        elif re.search(r"bt_prev_img_b_\d+\.tsr$", n) and code in MODE_TC:
            new = do_prev_label(img, code)
        if new is None:
            continue
        done.append(n)
        if preview:
            Image.fromarray(new, "RGBA").save(os.path.join(PREVIEW_DIR, f"{i:03d}_{n[8:].replace('.tsr', '')}.png"))
        enc = etcpak.compress_bc7(new.tobytes(), t["w"], t["h"])
        wb, hb = ((t["w"] + 3) // 4) * 16, (t["h"] + 3) // 4
        lin = np.frombuffer(enc, np.uint8).reshape(hb, wb)
        buf[off:off + t["blob"]] = txlib.swizzle(lin, wb, hb, 1 << t["bh"], t["blob"])
    return bytes(buf), done


if __name__ == "__main__":
    r = rdblib.RdiIndex()
    _, body = r.read_chk("MODESELECT.CHK")
    out, done = process(body, preview=True)
    print(len(done), "textures rewritten")
