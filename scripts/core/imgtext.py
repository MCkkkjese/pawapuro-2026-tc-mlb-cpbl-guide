"""貼圖內日文字樣 → 繁體中文 的小工具（RGBA numpy 陣列為單位）
 - erase_dark / erase_light：以 cv2.inpaint 抹掉「深色字」或「亮色字」
 - draw_text：PingFang TC 半粗，可描邊 / 置中 / 靠左右對齊 / 多行
 - make_pill：重畫圓角底板（用於 bt_b_* 的圖示下方標籤）
"""
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

PINGFANG = "/System/Library/AssetsV2/com_apple_MobileAsset_Font8/86ba2c91f017a3749571a82f2c6d890ac7ffb2fb.asset/AssetData/PingFang.ttc"
IDX = {"regular": 2, "medium": 6, "semibold": 10}


def font(size, weight="semibold"):
    return ImageFont.truetype(PINGFANG, int(size), index=IDX[weight])


def lum(a):
    return 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]


def bbox_of(mask):
    ys, xs = np.where(mask)
    if len(xs) == 0:
        return None
    return xs.min(), ys.min(), xs.max() + 1, ys.max() + 1


def _inpaint(img, mask, radius=3):
    """img RGBA；對 RGB 與 A 分別 inpaint（A 也要補，否則會留下透明洞）"""
    out = img.copy()
    m = (mask.astype(np.uint8)) * 255
    rgb = cv2.inpaint(np.ascontiguousarray(img[..., :3]), m, radius, cv2.INPAINT_TELEA)
    a = cv2.inpaint(np.ascontiguousarray(img[..., 3]), m, radius, cv2.INPAINT_TELEA)
    out[..., :3] = rgb
    out[..., 3] = a
    return out


def erase_by(img, box, pred, grow=2, radius=3):
    """box=(x0,y0,x1,y1)；pred(region_rgba)->bool mask（True=字）。回傳新圖與字的 bbox（絕對座標）"""
    x0, y0, x1, y1 = box
    reg = img[y0:y1, x0:x1]
    m = pred(reg)
    bb = bbox_of(m)
    if bb is None:
        return img, None
    if grow:
        k = np.ones((grow * 2 + 1, grow * 2 + 1), np.uint8)
        mg = cv2.dilate(m.astype(np.uint8), k) > 0
    else:
        mg = m
    full = np.zeros(img.shape[:2], bool)
    full[y0:y1, x0:x1] = mg
    out = _inpaint(img, full, radius)
    return out, (bb[0] + x0, bb[1] + y0, bb[2] + x0, bb[3] + y0)


def text_color(img, bbox, dark=True, q=8):
    x0, y0, x1, y1 = bbox
    reg = img[y0:y1, x0:x1].reshape(-1, 4)
    reg = reg[reg[:, 3] > 200]
    l = lum(reg[:, :3].astype(float))
    idx = np.argsort(l)
    sel = idx[: max(1, len(idx) // q)] if dark else idx[-max(1, len(idx) // q):]
    return tuple(int(v) for v in np.median(reg[sel, :3], axis=0))


def draw_text(img, text, anchor, size, fill, weight="semibold", align="center", stroke=0,
              stroke_fill=(0, 0, 0), max_w=None, line_gap=1.12, ss=4, bold=0.0, shear=0.0):
    """在 img 上畫字（alpha 合成）。anchor=(x,y)：align=center → 文字區中心；left → 左上；right → 右上。
    max_w：超過就等比縮小字級。bold：額外加粗(px)。"""
    lines = text.split("\n")
    f = font(size * ss, weight)
    def measure(f_):
        d = ImageDraw.Draw(Image.new("L", (8, 8)))
        ws = [d.textbbox((0, 0), ln, font=f_, stroke_width=int((stroke + bold) * ss))[2] for ln in lines]
        return max(ws)
    w = measure(f)
    if max_w and w / ss > max_w:
        size = size * max_w / (w / ss)
        f = font(size * ss, weight)
        w = measure(f)
    sw = int((stroke + bold) * ss)
    lh = int(size * ss * line_gap)
    H = lh * len(lines) + sw * 2 + 8 * ss
    W = int(w + sw * 2 + 8 * ss + abs(shear) * H)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for i, ln in enumerate(lines):
        lw = d.textbbox((0, 0), ln, font=f, stroke_width=sw)[2]
        if align == "center":
            tx = (W - lw) // 2
        elif align == "right":
            tx = W - lw - 4 * ss
        else:
            tx = 4 * ss
        ty = 4 * ss + i * lh
        if stroke:
            d.text((tx, ty), ln, font=f, fill=fill + (255,), stroke_width=sw, stroke_fill=stroke_fill + (255,))
        else:
            d.text((tx, ty), ln, font=f, fill=fill + (255,), stroke_width=int(bold * ss), stroke_fill=fill + (255,))
    if shear:
        lay = lay.transform(lay.size, Image.AFFINE, (1, shear, -shear * H / 2, 0, 1, 0), resample=Image.BICUBIC)
    lay = lay.resize((W // ss, H // ss), Image.LANCZOS)
    ax, ay = anchor
    if align == "center":
        px, py = ax - lay.width // 2, ay - lay.height // 2
    elif align == "right":
        px, py = ax - lay.width, ay
    else:
        px, py = ax, ay
    base = Image.fromarray(img, "RGBA")
    # alpha 合成要處理「底圖 alpha<255」：用 Porter-Duff over
    comp = Image.new("RGBA", base.size, (0, 0, 0, 0))
    comp.paste(lay, (int(px), int(py)))
    out = Image.alpha_composite(base, comp)
    return np.array(out), (int(px), int(py), int(px) + lay.width, int(py) + lay.height)


def make_pill(img, cx, y0, y1, w, color, alpha=255, ss=4):
    h = y1 - y0
    W = int(w)
    lay = Image.new("RGBA", (W * ss, h * ss), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle((0, 0, W * ss - 1, h * ss - 1), radius=int(h * ss * 0.28), fill=color + (alpha,))
    lay = lay.resize((W, h), Image.LANCZOS)
    base = Image.fromarray(img, "RGBA")
    comp = Image.new("RGBA", base.size, (0, 0, 0, 0))
    comp.paste(lay, (int(cx - W / 2), y0))
    # 直接覆蓋（先清空該區再貼）
    arr = np.array(base)
    x0 = int(cx - W / 2)
    region = np.array(comp)[y0:y1, max(0, x0):x0 + W]
    arr[y0:y1, max(0, x0):x0 + W] = region
    return arr
