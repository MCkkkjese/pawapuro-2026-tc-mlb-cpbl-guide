# -*- coding: utf-8 -*-
"""一鍵準備新球場：量界外標竿→算縮放→Blender 匯出→空座位貼圖→寫進 stadiums_extra.json
用法：python prep_stadium.py <name> <OOTP .obj> <STEM> <SPECT> <牆色 r,g,b>"""
import sys, os, json, subprocess, collections, shutil
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
BL = "/Applications/Blender.app/Contents/MacOS/Blender"
ATT = "/Volumes/威中Mac/Switch模擬器相關/重做實況野球/實況野球3D球場工具/mlb_3d_models/attendance"
name, src, stem, spect, col = sys.argv[1:6]
D = os.path.join(HERE, name.capitalize()); os.makedirs(D, exist_ok=True)

def export(scale, out):
    r = subprocess.run([BL, "-b", "--factory-startup", "--python", os.path.join(HERE, "blender_export_stadium.py"), "--", src, out],
                       env=dict(os.environ, XY_SCALE=str(scale)), capture_output=True, text=True)
    assert "EXPORTED" in r.stdout, r.stdout[-2000:] + r.stderr[-2000:]

def load(p):
    V = []; cur = None; pts = collections.defaultdict(list); tex = {}
    for l in open(p):
        if l.startswith("v "): V.append([float(x) for x in l.split()[1:4]])
        elif l.startswith("usemtl"): cur = l.split()[1]
        elif l.startswith("f "):
            for t in l.split()[1:]: pts[cur].append(int(t.split('/')[0]) - 1)
    return np.array(V), pts

def poles(V, pts):
    ks = [k for k in pts if "pole" in k.lower() and "foul" in k.lower()] or [k for k in pts if "pole" in k.lower()]
    if not ks: return None
    q = V[np.concatenate([pts[k] for k in ks])]
    q = q[q[:, 2] < 3]          # 只取地面附近
    ang = np.degrees(np.arctan2(q[:, 0], q[:, 1]))
    if (np.abs(ang) >= 38).sum() > 10:   # 黃色標竿材質也用在外野牆頂黃線（天使球場）→ 只取 ±45° 附近
        q = q[np.abs(ang) >= 38]
    out = []
    for s in (-1, 1):
        h = q[np.sign(q[:, 0]) == s]
        if len(h): c = h.mean(0); out.append((float(np.hypot(c[0], c[1])), float(np.degrees(np.arctan2(c[0], c[1])))))
    return out

tmp = os.path.join(D, "_s1.obj"); export(1.0, tmp)
V, pts = load(tmp); P = poles(V, pts)
print("scale1 poles (dist, deg):", P)
if P and len(P) == 2:
    dist = np.mean([p[0] for p in P]); scale = round(100.0 / dist, 3)
else:
    scale = 1.0; print("!! 找不到界外標竿，scale=1")
scale = float(np.clip(scale, 0.85, 1.15))
for f in os.listdir(D):
    if f.startswith("_s1."): os.remove(os.path.join(D, f))
obj = name + "_game.obj"; export(scale, os.path.join(D, obj))
V, pts = load(os.path.join(D, obj)); P2 = poles(V, pts)
print("scale", scale, "poles after:", P2, "tris", sum(len(v) for v in pts.values()) // 3)
# 空座位：把有觀眾的 seating_popularity2~4 換成 1 號（同顏色）
hd = os.path.join(HERE, "hd_tex_" + name); os.makedirs(hd, exist_ok=True)
mtl = open(os.path.join(D, obj[:-4] + ".mtl")).read()
curm = ""
for line in mtl.splitlines():
    if line.startswith("newmtl"): curm = line.split()[1]
    if "map_Kd" in line and ("seating_popularity" in line or "crowd" in os.path.basename(line).lower()):
        b = os.path.basename(line.split(None, 1)[1].strip())
        stemn, ext = os.path.splitext(b)
        suf = stemn[len("seating_popularity") + 1:] if "seating_popularity" in stemn else ""   # e.g. "_grey" or ""（甲骨文用 Crowd_new_* 烘焙觀眾貼圖）
        if not suf:   # 顏色寫在材質名（天使：seating_attendance1_red）
            for c in ("_red", "_blue", "_grey", "_green"):
                if curm.endswith(c): suf = c
        cand = os.path.join(ATT, "seating_popularity1" + suf + ".jpg")
        if not os.path.exists(cand): cand = os.path.join(ATT, "seating_popularity1.jpg")
        Image.open(cand).convert("RGB").save(os.path.join(hd, b + ".png")); print("  空座位", b, "←", os.path.basename(cand))
srcdir = os.path.dirname(src)
texd = [d for d in os.listdir(srcdir) if d.endswith("_Textures")]
ex = json.load(open(os.path.join(HERE, "stadiums_extra.json"))) if os.path.exists(os.path.join(HERE, "stadiums_extra.json")) else {}
ex[name] = dict(stem=stem, spect=spect, dir=os.path.basename(D), obj=obj, src=srcdir, tex=texd[0] if texd else None,
                hd_tex="hd_tex_" + name, solid={"default_material": [int(x) for x in col.split(",")], "color_e01": [235, 205, 40]},
                wall_ads=False, scale=scale)
json.dump(ex, open(os.path.join(HERE, "stadiums_extra.json"), "w"), ensure_ascii=False, indent=1)
print("OK", name)
