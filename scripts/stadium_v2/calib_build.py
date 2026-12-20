"""校正測試：看台貼圖改純黑、Default_Material 改 128 灰，量遊戲畫面實際顏色。"""
import os, numpy as np, inject_v2 as iv
_orig = iv.make_texture
def mt(G):
    img, a = _orig(G)
    names = " ".join(G["names"]).lower()
    if "seating_attendance3" in names or "seating_attendance2" in names:
        img = img.copy(); img[..., :3] = 0
    if G["names"][0].lower() == "default_material":
        img = img.copy(); img[..., :3] = 128
    return img, a
iv.make_texture = mt
iv.OUT = os.path.join(iv.STAD, "out_calib")
iv.build(); iv.install()
