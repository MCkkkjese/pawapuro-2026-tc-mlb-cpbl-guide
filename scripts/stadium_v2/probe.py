"""槽位可見性探針：每個可用槽位放一塊編號方塊，排在中外野上空，進遊戲一張截圖就知道哪些槽位會被畫出來。"""
import sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import inject_v2 as V, chkmodel, build_cpbl_mod
from PIL import Image, ImageDraw, ImageFont
FONT = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 150)
COL = {"p02": (220, 40, 40), "p03": (40, 180, 40), "p06": (40, 80, 230), "p07": (230, 200, 0), "p00": (160, 40, 200)}
def label_img(txt, col):
    im = Image.new("RGBA", (256, 256), (*col, 255)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 255, 255], outline=(0, 0, 0, 255), width=10)
    w = d.textlength(txt, font=FONT); d.text(((256 - w) / 2, 40), txt, font=FONT, fill=(255, 255, 255, 255))
    return np.array(im)
def quad(i, n_cols=27, size=4.6, gap=5.0, z=-118.0, y0=3.0):
    c, r = i % n_cols, i // n_cols
    x = (c - (n_cols - 1) / 2) * gap; y = y0 + r * gap; h = size / 2
    P = np.array([[x - h, y - h, z], [x + h, y - h, z], [x + h, y + h, z], [x - h, y + h, z]], np.float32)
    U = np.array([[0, 1], [1, 1], [1, 0], [0, 0]], np.float32)
    tri = [(0, 1, 2), (0, 2, 3)]
    pos = np.stack([P[list(t)] for t in tri]); uv = np.stack([U[list(t)] for t in tri])
    nor = np.tile(np.array([0, 0, 1], np.float32), (2, 3, 1))
    return pos, nor, uv
rdi = build_cpbl_mod.RepackRdiIndex()
out = {}
for n in ("DKOBE.CHK", "NKOBE.CHK"):
    _, raw = rdi.read_chk(n)
    M = chkmodel.parse(raw)
    kept, kept_tex, opaque, alpha = V.pick_slots(M); opaque = opaque[int(os.environ.get("PA",0)):int(os.environ.get("PB",999))]
    groups = []
    for j, m in enumerate(alpha):
        pos, nor, uv = quad(len(opaque) + j)
        groups.append(dict(key=f"A{j}", names=[m["mesh"]["name"]], pos=pos, norm=nor, uv=uv, img=label_img(f"A{j}", (255, 255, 255)), alpha=True))
    for i, m in enumerate(opaque):
        pos, nor, uv = quad(i)
        part = m["mesh"]["name"].split("_")[1]
        groups.append(dict(key=str(i), names=[m["mesh"]["name"]], pos=pos, norm=nor, uv=uv, img=label_img(str(i + int(os.environ.get("PA",0))), COL.get(part, (128, 128, 128))), alpha=False))
    body, rep = V.build_chk(raw, groups, n, slot_filter=lambda o: o[int(os.environ.get('PA',0)):int(os.environ.get('PB',999))])
    open(os.path.join(V.OUT, n), "wb").write(body)
    out[n] = [(r["group"].split(":")[0], r["slot_mesh"], r["flags"]) for r in rep]
json.dump(out, open(os.path.join(V.OUT, "probe_map.json"), "w"), ensure_ascii=False, indent=0)
print("probe OK")
